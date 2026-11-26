# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

source = Path(__file__).resolve().parents[1] / 'installer/modules/karyo_target/main.py'
spec = importlib.util.spec_from_file_location('karyo_installer_target', source)
module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class InstallerTargetTest(unittest.TestCase):
    def target(self, root):
        for relative in ('etc/systemd/system/lightdm.service.d', 'etc/systemd/system/graphical.target.wants',
                         'etc/lightdm/lightdm.conf.d', 'usr/libexec'):
            (root / relative).mkdir(parents=True, exist_ok=True)
        (root / 'etc/passwd').write_text('root:x:0:0:root:/root:/bin/bash\nowner:x:1000:1000::/home/owner:/bin/bash\n')
        for relative in module.LIVE_FILES:
            (root / relative).write_text('live-only fixture')
        (root / 'etc/resolv.conf').write_text('nameserver 192.0.2.53\n')

    def test_installed_owner_replaces_only_live_policy_without_starting_services(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            preserved=root / 'etc/lightdm/lightdm.conf.d/99-user.conf';preserved.write_text('preserve')
            calls=[];module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertTrue(all(not (root / name).exists() for name in module.LIVE_FILES))
            self.assertEqual(preserved.read_text(),'preserve')
            self.assertEqual(os.readlink(root / 'etc/resolv.conf'),'../run/systemd/resolve/stub-resolv.conf')
            self.assertEqual(calls,[['/usr/sbin/karyo-linux-owner','set-owner','owner'],
                                    ['/usr/sbin/update-initramfs','-u','-k','all']])
            self.assertEqual((root/'etc/lightdm/lightdm.conf.d/40-karyo-session.conf').read_text(),
                             '[Seat:*]\nuser-session=karyo\n')

    def test_failed_target_command_is_reported_before_later_jobs(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root);calls=[]
            def fail(argv):calls.append(argv);return 1
            with self.assertRaisesRegex(RuntimeError,'karyo-linux-owner'):
                module.configure_target(root,'owner',fail)
            self.assertEqual(len(calls),1)

    def test_unexpected_target_account_is_retained_without_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            with (root/'etc/passwd').open('a') as stream:stream.write('other:x:1001:1001::/home/other:/bin/bash\n')
            calls=[]
            with self.assertRaisesRegex(ValueError,'selected initial'):
                module.configure_target(root,'owner',lambda argv:calls.append(argv))
            self.assertFalse(calls)
            self.assertTrue(all((root / name).exists() for name in module.LIVE_FILES))
