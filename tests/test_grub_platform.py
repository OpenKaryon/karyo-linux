# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
from pathlib import Path
import unittest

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
