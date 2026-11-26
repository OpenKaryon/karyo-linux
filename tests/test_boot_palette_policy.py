# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / 'boot'), str(root / 'platform')]
from boot_palette_reader import appearance
from boot_palette_sync import automatic, selection


class BootPalettePolicy(unittest.TestCase):
    def test_owner_theme_and_accent_are_preserved(self):
        self.assertEqual(selection(appearance('[Appearance]\ntheme=dark\naccent=moss\n'), 12),
                         'karyo-dark-moss')
        self.assertEqual(selection(appearance(''), 23), 'karyo-light-terracotta')

    def test_auto_matches_de_day_night_boundary(self):
        value = appearance('[Appearance]\ntheme=auto\naccent=sage\n')
        for hour, scheme in ((6, 'dark'), (7, 'light'), (18, 'light'), (19, 'dark')):
            self.assertEqual(selection(value, hour), 'karyo-' + scheme + '-sage')

    def test_unknown_user_values_use_de_defaults(self):
        self.assertEqual(appearance('[Appearance]\ntheme=other\naccent=other\n'),
                         {'scheme': 'light', 'accent': 'terracotta'})

    def test_administrator_can_disable_following(self):
        self.assertTrue(automatic('KARYO_BOOT_APPEARANCE=auto\n'))
        self.assertFalse(automatic('KARYO_BOOT_APPEARANCE=manual\n'))
        self.assertFalse(automatic('KARYO_BOOT_APPEARANCE="auto extra"\n'))

    def test_factory_confirmation_requires_adopted_automatic_policy(self):
        from boot_palette_sync import synchronize
        with patch('boot_palette_sync.private_read', return_value='KARYO_BOOT_APPEARANCE=manual\n'):
            self.assertIn('disabled', synchronize('sync'))
            for operation in ('factory', 'confirm'):
                with self.assertRaisesRegex(ValueError, 'automatic'):
                    synchronize(operation)
