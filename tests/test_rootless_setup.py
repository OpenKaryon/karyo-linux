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

    def test_existing_runtime_socket_is_not_taken_for_a_finished_setup(self):
        # Another service can own the path directly or publish a link, even before its target exists.
        for target in ('docker.sock', 'other.sock', 'missing.sock'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as folder, \
                    patch.dict('os.environ', {}, clear=True), socket.socket(socket.AF_UNIX) as service:
                home = Path(folder);runtime = home / 'run';runtime.mkdir();published = runtime / 'docker.sock'
                if target != 'missing.sock':service.bind(str(runtime / target))
                if target != 'docker.sock':published.symlink_to(target)
                before = published.lstat().st_ino
                result = setup.initialize(home, home / '.config', home / 'state', runtime, run=self.refuse)
                self.assertIn('skipped', result)
                self.assertEqual(published.lstat().st_ino, before)
                self.assertEqual(self.phase(home / 'state'), 'existing-configuration')

    def test_existing_files_are_found_in_selected_and_default_directories(self):
        units = ('docker.service', 'docker.service.d/override.conf', 'docker.socket', 'default.target.wants/docker.service')
        names = [f'{root}/systemd/user/{unit}' for root in ('config', '.config', 'data', '.local/share', 'run') for unit in units]
        names += ['config/docker/daemon.json', '.config/docker/daemon.json', 'data/docker/engine-id', '.local/share/docker/engine-id']
        for name in names:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder, \
                    patch.dict('os.environ', {'XDG_DATA_HOME': str(Path(folder) / 'data')}, clear=True):
                home = Path(folder);existing = home / name
                existing.parent.mkdir(parents=True);existing.write_text('earlier user choice')
                result = setup.initialize(home, home / 'config', home / 'state', home / 'run', run=self.refuse)
                self.assertIn('skipped', result)
                self.assertEqual(existing.read_text(), 'earlier user choice')
                self.assertEqual(self.phase(home / 'state'), 'existing-configuration')

    def test_unrelated_user_units_still_allow_the_first_setup(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {}, clear=True):
            home = Path(folder)
            for name in ('.config/systemd/user/default.target.wants/sync.service', '.local/share/systemd/user/sync.service',
                         'run/systemd/user/sync.service', 'run/other.sock'):
                (home / name).parent.mkdir(parents=True, exist_ok=True);(home / name).write_text('unrelated')
            vendor = lambda argv, **kwargs: subprocess.CompletedProcess(argv, 1, b'ordinary setup failure')
            with self.assertRaisesRegex(RuntimeError, 'Upstream rootless setup failed'):
                setup.initialize(home, home / '.config', home / 'state', home / 'run', run=vendor)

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

    def test_upstream_and_detection_agree_on_xdg_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            variables = dict(XDG_CONFIG_HOME='relative', XDG_STATE_HOME='', XDG_DATA_HOME=str(home/'data'))
            with patch.dict('os.environ', variables, clear=True):
                def vendor(argv, **kwargs):
                    self.assertEqual(kwargs['env'], {'XDG_DATA_HOME': str(home/'data')})
                    return subprocess.CompletedProcess(argv, 1, b'ordinary setup failure')
                with self.assertRaisesRegex(RuntimeError, 'Upstream rootless setup failed'):
                    setup.initialize(home, home / '.config', home / 'state', home / 'run', run=vendor)
                self.assertEqual(dict(setup.os.environ), variables)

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

    def test_record_beyond_the_read_limit_is_not_a_decision(self):
        decision = b'{"schema": 1, "phase": "complete"}'
        with tempfile.TemporaryDirectory() as folder:
            state = Path(folder);intent = state / 'rootless.json'
            intent.write_bytes(decision.ljust(4096))
            self.assertIn('retained', setup.initialize(state, state, state, state, run=self.refuse))
            for raw in (decision.ljust(4097), decision.ljust(4097) + b'unread remainder'):
                intent.write_bytes(raw)
                with self.subTest(size=len(raw)), self.assertRaisesRegex(RuntimeError, 'unreadable or unsupported'):
                    setup.initialize(state, state, state, state, run=self.refuse)
                self.assertEqual(intent.read_bytes(), raw)

    def test_decision_in_the_default_directory_survives_a_new_state_variable(self):
        for phase, problem in (('complete', None), ('started', 'interrupted'), ('needs-review', 'setup failed')):
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {}, clear=True):
                home = Path(folder);state = home / 'moved/karyo-linux'
                earlier = home / '.local/state/karyo-linux/rootless.json';earlier.parent.mkdir(parents=True)
                earlier.write_text(json.dumps({'schema': 1, 'phase': phase}));before = earlier.read_bytes()
                if problem is None:
                    self.assertIn('retained', setup.initialize(home, home / '.config', state, home / 'run', run=self.refuse))
                else:
                    with self.assertRaisesRegex(RuntimeError, problem) as caught:
                        setup.initialize(home, home / '.config', state, home / 'run', run=self.refuse)
                    for location in (earlier, earlier.with_name('rootless-setup.log')):
                        self.assertIn(str(location), str(caught.exception))
                self.assertEqual(earlier.read_bytes(), before)
                self.assertFalse((state / 'rootless.json').exists())

    def test_only_absolute_xdg_values_replace_the_login_defaults(self):
        for value in ('', 'relative', '~/xdg', '/selected'):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as folder, \
                    patch.object(setup, 'initialize', return_value='initialized') as initialize:
                home = Path(folder);config, state = home / '.config', home / '.local/state'
                if value == '/selected':config = state = Path(value)
                self.assertEqual(self.run_main(folder, XDG_CONFIG_HOME=value, XDG_STATE_HOME=value), (0, ''))
                initialize.assert_called_once_with(home, config, state / 'karyo-linux', Path('/run/user/1000'))

    def test_first_timeout_reports_the_log_location(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(setup, 'initialize', side_effect=subprocess.TimeoutExpired('setup', 120)):
            status, message = self.run_main(folder)
        self.assertEqual(status, 1)
        self.assertIn(str(Path(folder) / 'karyo-linux/rootless-setup.log'), message)

    def refuse(self, *args, **kwargs):
        self.fail('Upstream setup must not run')

    def phase(self, state):
        return json.loads((state / 'rootless.json').read_text())['phase']

    def run_main(self, folder, **variables):
        """Run the entry point as an eligible Work user without the DE library."""
        account = SimpleNamespace(pw_name='example-user', pw_dir=folder)
        store = SimpleNamespace(settings=lambda name: SimpleNamespace(workstation=True))
        modules = {'karyo_profiles': SimpleNamespace(),
                   'karyo_profiles.storage': SimpleNamespace(ConfigStore=lambda: store)}
        environment = {'HOME': folder, 'XDG_RUNTIME_DIR': '/run/user/1000', 'XDG_STATE_HOME': folder, **variables}
        with patch.dict(sys.modules, modules), patch.object(setup.sys, 'argv', ['karyo-workstation-containers']), \
                patch.object(setup.os, 'getuid', return_value=1000), patch.object(setup.os, 'geteuid', return_value=1000), \
                patch.object(setup.pwd, 'getpwuid', return_value=account), patch.object(Path, 'is_file', return_value=True), \
                patch.dict(setup.os.environ, environment, clear=True), redirect_stderr(io.StringIO()) as errors:
            return setup.main(), errors.getvalue()
