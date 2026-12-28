# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import uuid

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

    def snapshot(self, root):
        """Include inodes, so that replacing a file with equal contents is visible."""
        result={}
        for path in root.rglob('*'):
            info=path.lstat()
            contents=os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
            result[str(path.relative_to(root))]=(info.st_mode,info.st_ino,contents)
        return result

    def test_repeated_target_configuration_changes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root);calls=[]
            keyboard=root/'etc/default/keyboard';keyboard.parent.mkdir()
            keyboard.write_text('# selected by installer\nXKBLAYOUT="de"\nXKBVARIANT="nodeadkeys"\n')
            module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertIn('XKBLAYOUT="de,us,ru"',keyboard.read_text())
            before=self.snapshot(root);first=calls.copy()
            module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertEqual(self.snapshot(root),before)
            self.assertEqual(calls,first*2)

    def test_failed_command_is_retried_against_an_unchanged_target(self):
        for failing,reached in (('karyo-linux-owner',1),('update-initramfs',2)):
            with self.subTest(failing=failing), tempfile.TemporaryDirectory() as directory:
                root=Path(directory);self.target(root);calls=[]
                with self.assertRaisesRegex(RuntimeError,failing):
                    module.configure_target(root,'owner',
                        lambda argv:calls.append(argv) or int(argv[0].endswith(failing)))
                self.assertEqual(len(calls),reached)
                before=self.snapshot(root);calls.clear()
                module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
                self.assertEqual([argv[0] for argv in calls],
                                 ['/usr/sbin/karyo-linux-owner','/usr/sbin/update-initramfs'])
                self.assertEqual(self.snapshot(root),before)

    def test_bind_mounted_resolver_is_retained_until_a_corrected_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root);calls=[]
            resolver=root/'etc/resolv.conf';original=resolver.read_text()
            with patch.object(Path,'is_mount',return_value=True), \
                    self.assertRaisesRegex(ValueError,'still a bind mount'):
                module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertFalse(calls)
            self.assertEqual(resolver.read_text(),original)
            module.configure_target(root,'owner',lambda argv:calls.append(argv) or 0)
            self.assertEqual(os.readlink(resolver),'../run/systemd/resolve/stub-resolv.conf')
            self.assertEqual(len(calls),2)

    def job(self, status=0, **values):
        """Run the Calamares entry point with synthetic global storage."""
        calamares=Mock();calamares.globalstorage.value.side_effect=values.get
        calamares.utils.target_env_call.return_value=status
        with patch.dict('sys.modules',libcalamares=calamares):
            return module.run(),calamares.utils.target_env_call

    def test_job_refuses_anything_but_a_mounted_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root);before=self.snapshot(root)
            for mount in (None,'relative',str(root)):
                with self.subTest(mount=mount):
                    result,call=self.job(rootMountPoint=mount,username='owner')
                    self.assertEqual(result,('Karyo target configuration failed',
                                             'Calamares has not mounted an installation target'))
                    call.assert_not_called()
            self.assertEqual(self.snapshot(root),before)
        # Omit the account name so that a regression here still cannot reach the running system.
        result,call=self.job(rootMountPoint='/')
        self.assertEqual(result[1],'Use the mounted installation target')
        call.assert_not_called()

    def test_job_reports_a_failed_command_and_accepts_the_next_attempt(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.target(root)
            with patch.object(Path,'is_mount',lambda path:path == root):
                self.assertEqual(self.job(1,rootMountPoint=str(root),username='owner')[0],
                                 ('Karyo target configuration failed',
                                  'Target command failed: /usr/sbin/karyo-linux-owner'))
                self.assertIsNone(self.job(rootMountPoint=str(root),username='owner')[0])


class InstallerSequenceTest(unittest.TestCase):
    def test_own_jobs_run_between_the_native_jobs_they_depend_on(self):
        installer=source.parents[2]
        block=(installer/'config/settings.conf').read_text().partition('  - exec:\n')[2].partition('\n  - ')[0]
        jobs=re.findall(r'^      - (\w+)$',block,re.MULTILINE)
        self.assertEqual(len(jobs),len(set(jobs)))
        self.assertEqual({name for name in jobs if name.startswith('karyo_')},
                         {path.name for path in (installer/'modules').iterdir()})
        for before,after in (
                ('partition','karyo_ext4'),              # the filesystem must exist
                ('karyo_ext4','mount'),                  # features change only while unmounted
                ('unpackfs','karyo_target'),
                ('keyboard','karyo_target'),             # extends the native keyboard file
                ('users','karyo_target'),                # verifies and records the new account
                ('karyo_target','displaymanager'),       # applies the separate autologin choice
                ('bootloader','karyo_grub_platform'),
                ('karyo_grub_platform','umount')):
            with self.subTest(before=before,after=after):
                self.assertLess(jobs.index(before),jobs.index(after))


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


class EncryptedStorageTest(unittest.TestCase):
    """Run the whole job against simulated partitions; no command executes."""
    def setUp(self):
        self.root,self.home='/dev/vda2','/dev/vda3'
        self.uuids={path:str(uuid.UUID(int=int(path[-1]))) for path in (self.root,self.home)}
        self.features={path:'has_journal extent' for path in self.uuids}
        self.rows=[{'mountPoint':'/boot/efi','device':'/dev/vda1','fs':'fat32','claimed':True,'uuid':'12AB-34CD'},
                   {'mountPoint':'','device':'/dev/vda4','fs':'linuxswap','claimed':True,'uuid':''}]
        self.rows+=[{'mountPoint':mount,'device':path,'fs':'ext4','claimed':True,'uuid':self.uuids[path]}
                    for mount,path in (('/',self.root),('/home',self.home))]
        self.mountinfo='';self.failing=None;self.ineffective=False;self.changes=[]

    def lstat(self, path):
        return SimpleNamespace(st_mode=stat.S_IFBLK,st_rdev=os.makedev(253,int(path[-1])))

    def command(self, program, *arguments):
        path=arguments[-1]
        if program == '/usr/sbin/blkid':return 'TYPE=ext4\nUUID='+self.uuids[path]+'\n'
        if arguments[0] == '-l':return 'Filesystem features:      '+self.features[path]+'\n'
        self.assertEqual((program,*arguments),('/usr/sbin/tune2fs','-O','encrypt',path))
        self.changes.append(path)
        if path == self.failing:raise RuntimeError('tune2fs failed on '+path)
        if not self.ineffective:self.features[path]+=' encrypt'
        return ''

    def install(self):
        values={'partitionChoices':{'install':'erase'},'partitions':self.rows}
        calamares=Mock();calamares.globalstorage.value.side_effect=values.get
        with patch.dict('sys.modules',libcalamares=calamares), \
                patch.object(ext4,'required',return_value=True), \
                patch.object(ext4,'command',self.command), \
                patch.object(ext4.os,'lstat',self.lstat), \
                patch.object(Path,'read_text',return_value=self.mountinfo):
            return ext4.run()

    def test_only_root_and_home_are_prepared_and_only_once(self):
        for _ in range(2):
            self.assertIsNone(self.install())
            self.assertEqual(self.changes,[self.root,self.home])

    def test_interrupted_preparation_continues_with_the_unprepared_partition(self):
        self.failing=self.home
        self.assertEqual(self.install(),('Cannot enable encrypted workspaces on this disk',
                                         'tune2fs failed on '+self.home))
        self.assertIn('encrypt',self.features[self.root])
        self.failing=None;self.changes.clear()
        self.assertIsNone(self.install())
        self.assertEqual(self.changes,[self.home])

    def test_mounted_or_reformatted_home_leaves_root_unchanged_too(self):
        for change,message in (({'mountinfo':'36 1 253:3 / /media/home rw - ext4 /dev/vda3 rw\n'},'mounted filesystem'),
                               ({'uuids':{**self.uuids,self.home:str(uuid.UUID(int=9))}},'identity changed')):
            with self.subTest(message=message), patch.multiple(self,**change):
                self.assertIn(message,self.install()[1])
                self.assertEqual(self.changes,[])

    def test_successful_command_without_the_feature_stops_installation(self):
        self.ineffective=True
        self.assertIn('lacks encryption support',self.install()[1])
        self.assertEqual(self.changes,[self.root])


class EncryptionRequirementTest(unittest.TestCase):
    def job(self, read_plan, present=True):
        """Return the job result and whether it reached the disk preparation."""
        path=sys.path.copy()
        with patch.dict('sys.modules',libcalamares=Mock(),composition_runtime=SimpleNamespace(read_plan=read_plan)), \
                patch.object(ext4.os.path,'lexists',return_value=present), \
                patch.object(ext4,'targets'), patch.object(ext4,'prepare') as prepare:
            result=ext4.run()
        self.assertEqual(sys.path,path)
        return result,prepare.called

    def test_disk_features_change_only_for_a_plan_with_encrypted_workspaces(self):
        read_plan=Mock()
        self.assertEqual(self.job(read_plan,present=False),(None,False))
        read_plan.assert_not_called()
        for modes,changed in ((('none','none'),False),(('none','fscrypt'),True)):
            with self.subTest(modes=modes):
                read_plan.return_value={'users':[{'workspaces':[{'home_encryption':mode}]} for mode in modes]}
                self.assertEqual(self.job(read_plan),(None,changed))

    def test_unreadable_plan_stops_instead_of_installing_without_encryption(self):
        result,changed=self.job(Mock(side_effect=ValueError('Unsupported installed composition plan')))
        self.assertEqual(result,('Cannot enable encrypted workspaces on this disk',
                                 'Unsupported installed composition plan'))
        self.assertFalse(changed)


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
