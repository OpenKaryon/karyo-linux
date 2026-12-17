# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
from pathlib import Path
import unittest
import runpy
import subprocess
import tempfile

source = Path(__file__).resolve().parents[1] / 'installer/modules/karyo_grub_platform/main.py'
spec = importlib.util.spec_from_file_location('karyo_grub_platform', source)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class GrubPlatformTest(unittest.TestCase):
    def test_efi_never_uses_the_bios_installation_device(self):
        self.assertEqual(module.arguments('efi', {'installPath': '/dev/other'}),
                         ['/usr/libexec/karyo-linux/grub-platform', 'efi'])

    def test_bios_retains_the_explicit_native_installation_device(self):
        self.assertEqual(module.arguments('bios', {'installPath': '/dev/disk/by-id/selected'}),
                         ['/usr/libexec/karyo-linux/grub-platform', 'bios', '/dev/disk/by-id/selected'])

    def test_bios_without_bootloader_does_not_change_package_or_disk_state(self):
        self.assertIsNone(module.arguments('bios', None))
        self.assertIsNone(module.arguments('bios', {'installPath': None}))

    def test_unknown_firmware_does_not_guess_a_platform(self):
        with self.assertRaises(ValueError):
            module.arguments('unknown', {'installPath': '/dev/disk/by-id/selected'})


class DiskPolicyTest(unittest.TestCase):
    def test_only_dedicated_layout_is_accepted_before_partitioning(self):
        installer = source.parents[2]
        check = runpy.run_path(str(installer/'modules/karyo_disk_policy/main.py'))['check_layout']
        check({'install':'erase'})
        for layout in ['manual', 'replace', 'alongside', None, 'none']:
            with self.assertRaises(ValueError):check({'install':layout})
        with self.assertRaises(ValueError):check(None)
        order = (installer/'config/settings.conf').read_text()
        self.assertIn('  - exec:\n      - karyo_disk_policy\n      - partition\n', order)

    def test_fallback_is_seeded_only_once_and_never_forced_by_maintenance(self):
        installer = source.parents[2]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ('/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed',
                         '/usr/lib/shim/shimx64.efi.signed'):
                file = root/path[1:]
                file.parent.mkdir(parents=True)
                file.touch()
            fallback = root/'boot/efi/EFI/BOOT'
            fallback.parent.mkdir(parents=True)
            script = (installer/'karyo-grub-install').read_text().replace('/usr/lib/', tmp+'/usr/lib/')
            script = script.replace('/boot/efi', tmp+'/boot/efi').replace('mountpoint -q', 'test -d')
            script = script.replace('exec /usr/sbin/grub-install', 'exec /bin/echo')
            def invoke(*args):
                return subprocess.run(['sh','-c',script,'grub','--target=x86_64-efi',*args],
                                      capture_output=True,text=True,check=True).stdout.split()
            self.assertIn('--force-extra-removable', invoke())
            fallback.mkdir()
            foreign = fallback/'BOOTX64.EFI'
            foreign.write_bytes(b'other loader')
            self.assertNotIn('--force-extra-removable', invoke('--efi-directory='+tmp+'/boot/efi'))
            self.assertEqual(foreign.read_bytes(), b'other loader')
            for arg in ('--force-extra-removable','--removable','--efi-directory=/elsewhere'):
                with self.assertRaises(subprocess.CalledProcessError):invoke(arg)
        self.assertIn('grub2/force_efi_extra_removable boolean false',
                      (installer/'karyo-grub-platform').read_text())


class WorkspaceStorageTest(unittest.TestCase):
    def setUp(self):
        from unittest.mock import Mock
        self.module = runpy.run_path(str(source.parents[2]/'modules/karyo_ext4/main.py'))
        self.row = {'mountPoint':'/', 'device':'/dev/vda2', 'fs':'ext4', 'claimed':True,
                    'uuid':'3456789a-1234-1234-1234-123456789abc'}
        self.choices = {'install':'erase'}
        self.command = Mock()
        self.prepare = self.module['prepare']
        self.prepare.__globals__['command'] = self.command

    def test_existing_or_ambiguous_targets_are_rejected(self):
        targets = self.module['targets']
        for fields in ({'claimed':False}, {'uuid':''}, {'fs':'vfat'}, {'device':'/tmp/file'}):
            with self.assertRaises(ValueError):targets(self.choices, [dict(self.row, **fields)])
        with self.assertRaises(ValueError):targets({'install':'manual'}, [self.row])
        with self.assertRaises(ValueError):targets(self.choices, [self.row, self.row])
        with self.assertRaises(ValueError):targets(self.choices, [self.row, dict(self.row, mountPoint='/home')])

    def test_preflight_both_devices_and_only_update_the_one_missing_encrypt(self):
        from unittest.mock import Mock
        home = dict(self.row, mountPoint='/home', device='/dev/vda3', uuid='1'+self.row['uuid'][1:])
        devices = self.module['targets'](self.choices, [self.row, home])
        self.prepare.__globals__['inspect'] = Mock(side_effect=[True, ValueError('changed')])
        with self.assertRaises(ValueError):self.prepare(devices)
        self.command.assert_not_called()
        self.prepare.__globals__['inspect'] = Mock(side_effect=[True, False, True, False, True])
        self.prepare(devices)
        self.command.assert_called_once_with('/usr/sbin/tune2fs', '-O', 'encrypt', '/dev/vda3')

    def test_inspection_requires_same_uuid_and_feature(self):
        from unittest.mock import patch
        from types import SimpleNamespace
        import stat
        with patch('os.lstat', return_value=SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=0)), \
                patch.object(Path, 'read_text', return_value=''):
            self.command.side_effect = ['TYPE=ext4\nUUID=other\n']
            with self.assertRaisesRegex(ValueError, 'identity'):
                self.module['inspect']('/dev/vda2', self.row['uuid'])
            self.command.side_effect = ['TYPE=ext4\nUUID='+self.row['uuid'], 'Filesystem features: encrypt extents']
            self.assertTrue(self.module['inspect']('/dev/vda2', self.row['uuid']))
