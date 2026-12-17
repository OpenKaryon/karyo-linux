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
