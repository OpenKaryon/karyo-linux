# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('rootless_setup', Path(__file__).parents[1] / 'platform/rootless_setup.py')
setup = importlib.util.module_from_spec(spec);spec.loader.exec_module(setup)


class ContainerDefaults(unittest.TestCase):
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
