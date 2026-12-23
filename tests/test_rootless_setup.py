# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import redirect_stderr
import importlib.util
import io
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('rootless_setup', Path(__file__).parents[1] / 'platform/rootless_setup.py')
setup = importlib.util.module_from_spec(spec);spec.loader.exec_module(setup)


class ContainerDefaults(unittest.TestCase):
    def test_opaque_catalog_role_does_not_disable_native_workstation_setup(self):
        try:
            from karyo_profiles.model import DesktopSettings
        except ModuleNotFoundError:
            self.skipTest('Installed DE profile library is required for eligibility checks')
        account = SimpleNamespace(pw_name='example-user',pw_dir='/home/example-user')
        for enabled in (True,False):
            settings = DesktopSettings(workstation=enabled,application_role='w_example')
            store = SimpleNamespace(settings=lambda name:settings)
            with self.subTest(enabled=enabled), patch.object(setup.sys,'argv',['karyo-workstation-containers']), \
                    patch.object(setup.os,'getuid',return_value=1000), patch.object(setup.os,'geteuid',return_value=1000), \
                    patch.object(setup.pwd,'getpwuid',return_value=account), patch.object(Path,'is_file',return_value=True), \
                    patch('karyo_profiles.storage.ConfigStore',return_value=store), \
                    patch.dict(setup.os.environ,{'HOME':account.pw_dir,'XDG_RUNTIME_DIR':'/run/user/1000'},clear=True), \
                    patch.object(setup,'initialize',return_value='initialized') as initialize:
                self.assertEqual(setup.main(),0)
                self.assertEqual(initialize.call_count,1 if enabled else 0)

    def test_existing_context_and_later_choices_are_preserved(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {}, clear=True):
            home = Path(folder);(home / '.docker').mkdir()
            config = home / '.docker/config.json';config.write_text('{"currentContext":"my-remote"}')
            result = setup.initialize(home, home / '.config', home / 'state', home / 'run', run=lambda *a, **k: self.fail('Existing configuration must not run vendor setup'))
            self.assertIn('skipped', result)
            self.assertEqual(config.read_text(), '{"currentContext":"my-remote"}')

    def test_first_setup_uses_upstream_and_does_not_reselect_later(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {}, clear=True):
            home = Path(folder);runtime = home / 'run';runtime.mkdir();sock = socket.socket(socket.AF_UNIX)
            try:
                def vendor(argv, **kwargs):
                    self.assertEqual(argv, ['/usr/bin/dockerd-rootless-setuptool.sh', 'install'])
                    sock.bind(str(runtime / 'docker.sock'))
                    return subprocess.CompletedProcess(argv, 0, b'upstream setup completed')
                setup.initialize(home, home / '.config', home / 'state', runtime, run=vendor)
                (home / '.docker').mkdir();context = home / '.docker/config.json';context.write_text('later-user-choice')
                setup.initialize(home, home / '.config', home / 'state', runtime, run=lambda *a, **k: self.fail('Do not repeat first-login setup'))
                self.assertEqual(context.read_text(), 'later-user-choice')
                self.assertEqual(json.loads((home / 'state/rootless.json').read_text())['phase'], 'complete')
            finally:sock.close()

    def test_failed_setup_is_not_retried_or_deleted_automatically(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {}, clear=True):
            home = Path(folder)
            def vendor(argv, **kwargs):
                partial = home / '.config/systemd/user';partial.mkdir(parents=True)
                (partial / 'docker.service').write_text('upstream partial unit')
                return subprocess.CompletedProcess(argv, 1, b'ordinary setup failure')
            with self.assertRaises(RuntimeError):
                setup.initialize(home, home / '.config', home / 'state', home / 'run', run=vendor)
            with self.assertRaisesRegex(RuntimeError, 'earlier setup failed'):
                setup.initialize(home, home / '.config', home / 'state', home / 'run', run=lambda *a, **k: self.fail('An incomplete operation needs review'))
            self.assertEqual((home / '.config/systemd/user/docker.service').read_text(), 'upstream partial unit')
            self.assertEqual(json.loads((home / 'state/rootless.json').read_text())['phase'], 'needs-review')

    def test_timeout_keeps_bounded_partial_output_and_the_earlier_log(self):
        for output in (b'x' * setup.PARTIAL_LIMIT + b'stalled step', b'short', None):
            with self.subTest(size=len(output or b'')), tempfile.TemporaryDirectory() as folder, \
                    patch.dict('os.environ', {}, clear=True):
                home = Path(folder);state = home / 'state';state.mkdir()
                log = state / 'rootless-setup.log';log.write_bytes(b'earlier attempt\n')
                def vendor(argv, **kwargs):
                    raise subprocess.TimeoutExpired(argv, kwargs['timeout'], output=output)
                with self.assertRaises(subprocess.TimeoutExpired):
                    setup.initialize(home, home / '.config', state, home / 'run', run=vendor)
                self.assertEqual(log.read_bytes(), b'earlier attempt\n' + (output or b'')[-setup.PARTIAL_LIMIT:])
                self.assertEqual(json.loads((state / 'rootless.json').read_text())['phase'], 'needs-review')

    def test_finished_decisions_stay_idempotent(self):
        for phase in ('complete', 'existing-configuration'):
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as folder:
                state = Path(folder);intent = state / 'rootless.json'
                intent.write_text(json.dumps({'schema': 1, 'phase': phase}));before = intent.read_bytes()
                result = setup.initialize(state, state, state, state, run=lambda *a, **k: self.fail('Setup must not repeat'))
                self.assertIn('retained', result)
                self.assertEqual(intent.read_bytes(), before)

    def test_unfinished_or_malformed_intent_fails_later_runs_with_locations(self):
        cases = ((b'{"schema": 1, "phase": "started"}', 'interrupted'),
                 (b'{"schema": 1, "phase": "needs-review"}', 'setup failed'),
                 (b'{"schema": 1, "phase": ["complete"]}', 'unsupported'),
                 (b'{"schema": 2, "phase": "complete"}', 'unsupported'),
                 (b'[]', 'unreadable'), (b'{"schema": 1,', 'unreadable'), (b'\xff', 'unreadable'), (b'', 'unreadable'))
        for raw, reason in cases:
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as folder:
                state = Path(folder) / 'karyo-linux';state.mkdir()
                intent = state / 'rootless.json';intent.write_bytes(raw)
                log = state / 'rootless-setup.log';log.write_bytes(b'evidence')
                status, message = self.run_main(folder)
                self.assertEqual(status, 1)
                for expected in (reason, str(intent), str(log)):
                    self.assertIn(expected, message)
                self.assertEqual((intent.read_bytes(), log.read_bytes()), (raw, b'evidence'))

    def test_first_timeout_reports_the_log_location(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(setup, 'initialize', side_effect=subprocess.TimeoutExpired('setup', 120)):
            status, message = self.run_main(folder)
        self.assertEqual(status, 1)
        self.assertIn(str(Path(folder) / 'karyo-linux/rootless-setup.log'), message)

    def run_main(self, folder):
        """Run the entry point as an eligible Work user without the DE library."""
        account = SimpleNamespace(pw_name='example-user', pw_dir=folder)
        store = SimpleNamespace(settings=lambda name: SimpleNamespace(workstation=True))
        modules = {'karyo_profiles': SimpleNamespace(),
                   'karyo_profiles.storage': SimpleNamespace(ConfigStore=lambda: store)}
        environment = {'HOME': folder, 'XDG_RUNTIME_DIR': '/run/user/1000', 'XDG_STATE_HOME': folder}
        with patch.dict(sys.modules, modules), patch.object(setup.sys, 'argv', ['karyo-workstation-containers']), \
                patch.object(setup.os, 'getuid', return_value=1000), patch.object(setup.os, 'geteuid', return_value=1000), \
                patch.object(setup.pwd, 'getpwuid', return_value=account), patch.object(Path, 'is_file', return_value=True), \
                patch.dict(setup.os.environ, environment, clear=True), redirect_stderr(io.StringIO()) as errors:
            return setup.main(), errors.getvalue()
