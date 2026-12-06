# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import json
from pathlib import Path
import socket
import subprocess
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
            setup.initialize(home, home / '.config', home / 'state', home / 'run', run=lambda *a, **k: self.fail('An incomplete operation needs review'))
            self.assertEqual((home / '.config/systemd/user/docker.service').read_text(), 'upstream partial unit')
            self.assertEqual(json.loads((home / 'state/rootless.json').read_text())['phase'], 'needs-review')
