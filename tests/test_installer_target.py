# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

source = Path(__file__).resolve().parents[1] / 'installer/modules/karyo_target/main.py'
spec = importlib.util.spec_from_file_location('karyo_installer_target', source)
module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
ext4_source = source.parents[1] / 'karyo_ext4/main.py'
ext4_spec = importlib.util.spec_from_file_location('karyo_installer_ext4', ext4_source)
ext4 = importlib.util.module_from_spec(ext4_spec);ext4_spec.loader.exec_module(ext4)
policy_source = source.parents[1] / 'karyo_disk_policy/main.py'
policy_spec = importlib.util.spec_from_file_location('karyo_installer_disk_policy', policy_source)
policy = importlib.util.module_from_spec(policy_spec);policy_spec.loader.exec_module(policy)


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

    def test_absent_optional_live_directories_do_not_stop_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            for relative in module.OPTIONAL_LIVE_DIRECTORIES:shutil.rmtree(root/relative)
            calls=[];module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertEqual(len(calls),2)
            self.assertTrue(all(not (root / name).exists() for name in module.LIVE_FILES))
            self.assertFalse((root/'etc/systemd/system/lightdm.service.d').exists())
            self.assertTrue((root/'etc/lightdm/lightdm.conf.d/40-karyo-session.conf').is_file())

    def test_existing_optional_live_directories_are_still_verified(self):
        for relative in module.OPTIONAL_LIVE_DIRECTORIES:
            for kind in ('link', 'dangling', 'file'):
                with self.subTest(relative=relative,kind=kind), tempfile.TemporaryDirectory() as directory:
                    root=Path(directory);self.target(root)
                    path=root/relative;moved=root/'elsewhere';path.rename(moved)
                    if kind == 'file':path.write_text('not a directory')
                    else:path.symlink_to(moved if kind == 'link' else root/'absent')
                    retained=sorted(moved.iterdir());calls=[]
                    with self.assertRaisesRegex(ValueError,'Unexpected target directory: '+relative):
                        module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
                    self.assertFalse(calls)
                    self.assertEqual(sorted(moved.iterdir()),retained)

    def test_absent_required_directories_still_stop_installation(self):
        for relative in ('etc/systemd/system/graphical.target.wants', 'etc/lightdm', 'usr/libexec'):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as directory:
                root=Path(directory);self.target(root);shutil.rmtree(root/relative);calls=[]
                with self.assertRaisesRegex(ValueError,'Unexpected target directory: '+relative):
                    module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
                self.assertFalse(calls)

    def test_non_ascii_full_name_is_read_independently_of_locale(self):
        read_text=Path.read_text
        def ascii_locale(path, encoding=None, errors=None):
            return read_text(path, encoding=encoding or 'ascii', errors=errors)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            (root/'etc/passwd').write_bytes('root:x:0:0:root:/root:/bin/bash\n'
                'owner:x:1000:1000:Zo\u00eb \u0418\u0432\u0430\u043d\u043e\u0432\u0430:/home/owner:/bin/bash\n'.encode('utf-8'))
            with patch.object(Path,'read_text',ascii_locale):
                module.configured_account(root,'owner')


class EarlyAccountNameTest(unittest.TestCase):
    def early(self, username, layout='erase'):
        """Run the job that precedes partitioning against synthetic choices."""
        values={'partitionChoices':{'install':layout},'username':username}
        calamares=Mock();calamares.globalstorage.value.side_effect=values.get
        with patch.dict('sys.modules',libcalamares=calamares):return policy.run()

    def test_early_check_agrees_with_the_target_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'etc').mkdir()
            for name in ('owner','_owner','owner-2_b','a'*31):
                with self.subTest(name=name):
                    (root/'etc/passwd').write_text(name+':x:1000:1000::/home/'+name+':/bin/bash\n')
                    module.configured_account(root,name)
                    self.assertIsNone(self.early(name))
            for name in ('owner$','Owner','2owner','-owner','owner\n','ow/ner','$(id)','','a'*32):
                with self.subTest(name=name):
                    with self.assertRaisesRegex(ValueError,'ordinary account name'):
                        module.configured_account(root,name)
                    self.assertEqual(self.early(name)[0],'Unsupported account name')

    def test_absent_name_and_unsupported_layout_keep_their_outcomes(self):
        self.assertIsNone(self.early(None))
        self.assertEqual(self.early('owner$',layout='manual')[0],'Unsupported installation layout')


class Ext4FailureTest(unittest.TestCase):
    def failure(self, stdout, stderr):
        """Run the module against a mocked tune2fs failure; no command executes."""
        values={'partitionChoices':{'install':'erase'},
                'partitions':[{'mountPoint':'/', 'device':'/dev/vda2', 'fs':'ext4', 'claimed':True,
                               'uuid':'3456789a-1234-1234-1234-123456789abc'}]}
        calamares=Mock();calamares.globalstorage.value.side_effect=values.get
        argv=('/usr/sbin/tune2fs','-O','encrypt','/dev/vda2')
        error=subprocess.CalledProcessError(1,argv,output=stdout,stderr=stderr)
        with patch.dict('sys.modules',libcalamares=calamares), \
                patch.object(ext4,'required',return_value=True), \
                patch.object(ext4,'inspect',return_value=False), \
                patch.object(ext4.subprocess,'check_output',side_effect=error) as check_output:
            title,message=ext4.run()
        check_output.assert_called_once()
        self.assertEqual(check_output.call_args.args,(argv,))
        self.assertEqual(title,'Cannot enable encrypted workspaces on this disk')
        self.assertTrue(message.startswith('/usr/sbin/tune2fs failed on /dev/vda2 with exit status 1'))
        return message

    def test_both_output_streams_are_reported(self):
        message=self.failure('\nPlease run e2fsck -f on the filesystem.\n\n','tune2fs 1.47.2 (1-Jan-2025)\n')
        self.assertTrue(message.endswith(
            ': Please run e2fsck -f on the filesystem. tune2fs 1.47.2 (1-Jan-2025)'))

    def test_long_output_is_bounded_and_keeps_the_final_cause(self):
        message=self.failure('o'*100000,'e'*100000+'\nBad magic number in super-block\n')
        self.assertLess(len(message),ext4.DETAIL_LIMIT+100)
        self.assertTrue(message.endswith('Bad magic number in super-block'))

    def test_missing_output_still_reports_the_status(self):
        self.assertTrue(self.failure(None,None).endswith('with exit status 1'))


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

    def test_empty_layout_is_unset_and_other_settings_survive(self):
        before = 'XKBMODEL="pc105"\nXKBLAYOUT=""\nXKBVARIANT=""\nXKBOPTIONS="compose:ralt"\n'
        result = module.keyboard_defaults(before)
        self.assertEqual(result, 'XKBMODEL="pc105"\nXKBLAYOUT="us,ru"\nXKBVARIANT=","\n'
                                 'XKBOPTIONS="compose:ralt,grp:alt_shift_toggle"\n')
        self.assertEqual(module.keyboard_defaults(result), result)

    def test_rejected_values_leave_the_native_file_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory);path = root/'etc/default/keyboard';path.parent.mkdir(parents=True)
            for line in ('XKBLAYOUT=","', 'XKBLAYOUT="us,"', 'XKBLAYOUT="../us"', 'XKBLAYOUT="/etc/passwd"',
                         'XKBLAYOUT="$(id)"', 'XKBLAYOUT=us ru', 'XKBLAYOUT="us',
                         'XKBVARIANT="intl,dvorak"', 'XKBOPTIONS="grp:toggle;id"'):
                with self.subTest(line=line):
                    path.write_text(line + '\n')
                    with self.assertRaises(ValueError):module.configure_keyboard(root)
                    self.assertEqual(path.read_text(), line + '\n')
                    self.assertEqual(list(path.parent.iterdir()), [path])
