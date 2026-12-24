# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the distribution login policy without a display or personal wallet."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

PLATFORM = Path(__file__).resolve().parents[1] / 'platform'
loader = SourceFileLoader('wallet', str(PLATFORM / 'home-wallet'))
wallet = module_from_spec(spec_from_loader('wallet', loader))
with patch.dict('sys.modules', dbus=SimpleNamespace(DBusException=RuntimeError, String=str,
                                                    Array=lambda paths, signature: paths,
                                                    PROPERTIES_IFACE='org.freedesktop.DBus.Properties')):
    loader.exec_module(wallet)


class WalletTest(unittest.TestCase):
    def setUp(self):
        self.env = dict(XDG_RUNTIME_DIR='/run/user/1010',
                        PAM_KWALLET5_LOGIN='/run/user/1010/kwallet5.socket',
                        DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/1010/bus',
                        WAYLAND_DISPLAY='wayland-0', UNRELATED='ignored', PATH='/tmp')
        self.directory = SimpleNamespace(st_uid=1010, st_mode=stat.S_IFDIR | 0o700)
        self.socket = SimpleNamespace(st_uid=1010, st_mode=stat.S_IFSOCK | 0o600)

    def test_vendor_environment_is_minimal(self):
        with patch.object(Path, 'lstat', side_effect=[self.directory, self.socket]):
            env = wallet.handoff_environment(self.env, 1010)
        self.assertNotIn('UNRELATED', env)
        self.assertEqual(env['PATH'], '/usr/bin:/bin')
        self.assertEqual(env['PAM_KWALLET5_LOGIN'], self.env['PAM_KWALLET5_LOGIN'])

    def test_no_handoff_for_unrelated_sessions(self):
        self.assertIsNone(wallet.handoff_environment({}, 1010))
        self.assertIsNone(wallet.handoff_environment(self.env, 0))
        self.assertIsNone(wallet.handoff_environment(self.env, 1011))
        self.env['PAM_KWALLET5_LOGIN'] = '/tmp/other.socket'
        self.assertIsNone(wallet.handoff_environment(self.env, 1010))

    def test_invalid_socket_and_runtime(self):
        for entry, attr, value in [(self.directory, 'st_mode', stat.S_IFDIR | 0o777),
                                   (self.socket, 'st_uid', 1011),
                                   (self.socket, 'st_mode', stat.S_IFLNK)]:
            with patch.object(entry, attr, value), patch.object(
                    Path, 'lstat', side_effect=[self.directory, self.socket]):
                self.assertIsNone(wallet.handoff_environment(self.env, 1010))

    def test_only_an_open_default_collection_is_ready(self):
        bus = Mock()
        bus.get_name_owner.return_value = ':1.23'
        obj = bus.get_object.return_value
        obj.ReadAlias.return_value = '/collection/other'
        self.assertFalse(wallet.ready(bus))
        obj.Get.assert_not_called()
        obj.ReadAlias.return_value = wallet.DEFAULT
        obj.Get.return_value = False
        self.assertTrue(wallet.ready(bus))
        obj.ReadAlias.assert_called_with('default', dbus_interface='org.freedesktop.Secret.Service',
                                         timeout=0.25)
        obj.Unlock.assert_not_called()
        self.assertEqual({call.args[0] for call in bus.get_object.call_args_list}, {':1.23'})

    @patch.object(wallet.time, 'sleep')
    def test_attach_once_after_pam_open(self, sleep):
        bus = Mock()
        obj = bus.get_object.return_value
        obj.ReadAlias.return_value = wallet.DEFAULT
        obj.Get.side_effect = [True, True, True, False]
        obj.isOpen.side_effect = [False, True]
        obj.Unlock.return_value = ([], '/prompt')
        self.assertTrue(wallet.ready(bus))
        obj.Unlock.assert_called_once_with([wallet.DEFAULT],
                                           dbus_interface='org.freedesktop.Secret.Service', timeout=0.25)
        obj.Prompt.assert_called_once()

    @patch.object(wallet.time, 'sleep')
    def test_do_not_prompt_for_a_closed_wallet_or_foreign_provider(self, sleep):
        bus = Mock()
        obj = bus.get_object.return_value
        obj.ReadAlias.return_value = wallet.DEFAULT
        obj.Get.return_value = True
        obj.isOpen.return_value = False
        with patch.object(wallet.time, 'monotonic', side_effect=[0, 0, 3]):
            self.assertFalse(wallet.ready(bus))
        bus.get_name_owner.side_effect = [':1.2', ':1.3']
        self.assertFalse(wallet.ready(bus))
        obj.Unlock.assert_not_called()
        obj.Prompt.assert_not_called()

    def test_greeter_is_installed_without_changing_authentication_or_autologin(self):
        import json
        conf = (PLATFORM / '40-karyo-greeter.conf').read_text()
        self.assertEqual([line for line in conf.splitlines() if '=' in line],
                         ['greeter-session=karyo-lightdm-greeter'])
        root = PLATFORM.parent
        policy = json.loads((root / 'packages/session_policy.json').read_text())['package']
        self.assertTrue(any(x.startswith('karyo-lightdm-greeter (') for x in policy['depends']))
        for edition in ('standard', 'workstation'):
            packages = json.loads((root / 'images' / (edition + '.json')).read_text())['packages']
            self.assertIn('karyo-linux-session-policy=' + policy['version'], packages)
            self.assertEqual(sum(p.startswith('karyo-lightdm-greeter=') for p in packages), 1)
            self.assertIn('lightdm-gtk-greeter', packages)

    def test_installer_alias_tracks_install_and_removal(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as path:
            def invoke(script, action):
                return subprocess.check_output(
                    ['/bin/sh', str(PLATFORM / script), action],
                    env={'PATH': path}, text=True).strip()

            for name, body in [('systemctl', 'exit 0'), ('update-alternatives', 'echo "$@"')]:
                tool = Path(path) / name
                tool.write_text('#!/bin/sh\n' + body + '\n')
                tool.chmod(0o755)
            alias = '/usr/share/xgreeters/lightdm-greeter.desktop'
            entry = '/usr/share/xgreeters/karyo-lightdm-greeter.desktop'
            self.assertEqual(invoke('postinst', 'configure'),
                             f'--install {alias} lightdm-greeter {entry} 70')
            self.assertEqual(invoke('postrm', 'upgrade'), '')
            self.assertEqual(invoke('postrm', 'remove'), f'--remove lightdm-greeter {entry}')

    def test_only_regular_lightdm_login_uses_wallet(self):
        conf = (PLATFORM / '40-karyo-wallet.conf').read_text()
        self.assertEqual([line for line in conf.splitlines() if '=' in line],
                         ['pam-service=karyo-lightdm'])
        rules = (PLATFORM / 'karyo-lightdm').read_text().splitlines()
        self.assertEqual([line for line in rules if line and not line.startswith('#')],
                         ['@include lightdm', '-auth optional pam_kwallet5.so',
                          '-session optional pam_kwallet5.so auto_start'])


if __name__ == '__main__':
    unittest.main()
