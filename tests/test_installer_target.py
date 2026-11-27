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
                         'etc/lightdm/lightdm.conf.d', 'usr/libexec', 'usr/lib'):
            (root / relative).mkdir(parents=True, exist_ok=True)
        (root / 'etc/passwd').write_text('root:x:0:0:root:/root:/bin/bash\nowner:x:1000:1000::/home/owner:/bin/bash\n')
        for relative in module.LIVE_FILES:
            (root / relative).write_text('live-only fixture')
        (root / 'etc/resolv.conf').write_text('nameserver 192.0.2.53\n')
        (root / 'usr/lib/os-release').write_text('NAME=Karyo\nID=karyo\n')
        (root / 'etc/os-release').write_text('NAME=Karyo\nID=karyo\nIMAGE_ID=live\nBUILD_ID=20261127T010000Z\n')

    def test_installed_owner_replaces_only_live_policy_without_starting_services(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            preserved=root / 'etc/lightdm/lightdm.conf.d/99-user.conf';preserved.write_text('preserve')
            calls=[];module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertTrue(all(not (root / name).exists() for name in module.LIVE_FILES))
            self.assertEqual(preserved.read_text(),'preserve')
            self.assertEqual(os.readlink(root / 'etc/resolv.conf'),'../run/systemd/resolve/stub-resolv.conf')
            self.assertEqual(os.readlink(root / 'etc/os-release'),'../usr/lib/os-release')
            self.assertNotIn('IMAGE_ID', (root / 'usr/lib/os-release').read_text())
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

    def test_unexpected_identity_is_retained_before_other_target_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            path=root/'etc/os-release';path.write_text('NAME=Administrator\nID=custom\n')
            calls=[]
            with self.assertRaisesRegex(ValueError,'Unexpected live identity contents'):
                module.configure_target(root,'owner',lambda argv:calls.append(argv))
            self.assertFalse(calls)
            self.assertEqual(path.read_text(),'NAME=Administrator\nID=custom\n')
            self.assertTrue(all((root / name).exists() for name in module.LIVE_FILES))

    def test_installed_identity_link_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            module.configure_identity(root)
            module.configure_identity(root)
            self.assertEqual(os.readlink(root/'etc/os-release'),'../usr/lib/os-release')


class KeyboardDefaultsTest(unittest.TestCase):
    def test_selected_variant_and_unrelated_options_survive(self):
        before = '# selected by installer\nXKBMODEL="pc105"\nXKBLAYOUT="de"\nXKBVARIANT="nodeadkeys"\nXKBOPTIONS="compose:ralt"\n'
        result = module.keyboard_defaults(before)
        self.assertIn('XKBLAYOUT="de,us,ru"', result)
        self.assertIn('XKBVARIANT="nodeadkeys,,"', result)
        self.assertIn('XKBOPTIONS="compose:ralt,grp:alt_shift_toggle"', result)
        self.assertIn('XKBMODEL="pc105"', result)
        self.assertIn('# selected by installer', result)
        self.assertEqual(module.keyboard_defaults(result), result)

    def test_russian_first_and_explicit_switch_remain(self):
        result = module.keyboard_defaults('XKBLAYOUT=ru\nXKBOPTIONS=grp:caps_toggle\n')
        self.assertIn('XKBLAYOUT="ru,us"', result)
        self.assertIn('XKBOPTIONS="grp:caps_toggle"', result)

    def test_four_selected_layouts_are_not_replaced(self):
        result = module.keyboard_defaults('XKBLAYOUT=de,fr,gb,pl\nXKBVARIANT=,oss,,\n')
        self.assertIn('XKBLAYOUT="de,fr,gb,pl"', result)
        self.assertIn('XKBVARIANT=",oss,,"', result)

    def test_missing_config_gets_shared_defaults(self):
        result = module.keyboard_defaults('')
        self.assertIn('XKBLAYOUT="us,ru"', result)
        self.assertIn('grp:alt_shift_toggle', result)
