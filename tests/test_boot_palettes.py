# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "boot"))
from boot_palettes import ACCENTS, SCHEMES, all_themes, blend, rgb, theme_name


class BootPalettes(unittest.TestCase):
    def test_complete_finite_selection(self):
        names = all_themes()
        self.assertEqual(len(names), 12)
        self.assertEqual(len(set(names)), 12)
        self.assertIn("karyo-dark-moss", names)
        for scheme in SCHEMES:
            for accent in ACCENTS:
                self.assertIn(theme_name(scheme, accent), names)

    def test_unknown_palette_is_not_a_path(self):
        for scheme, accent in (("../light", "moss"), ("light", "../../other"),
                               ("auto", "moss"), ("dark", "")):
            with self.assertRaises(ValueError):
                theme_name(scheme, accent)

    def test_palette_math(self):
        self.assertEqual(rgb("#ffffff"), (1, 1, 1))
        self.assertEqual(blend("#000000", "#ffffff", 0.18), "#2e2e2e")
        self.assertEqual(blend("#7a8a5e", "#f5ead8", 0), "#7a8a5e")


if __name__ == "__main__":
    unittest.main()
