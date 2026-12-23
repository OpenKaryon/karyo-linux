# SPDX-License-Identifier: GPL-3.0-or-later
"""Completion must survive installs without recommended packages."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class TerminalDefaults(unittest.TestCase):
    def test_completion_is_part_of_both_images_and_the_base_list(self):
        for edition in ("standard", "workstation"):
            with self.subTest(edition=edition):
                packages = load(f"images/{edition}.json")["packages"]
                names = {package.partition("=")[0] for package in packages}
                self.assertIn("karyo-terminal", names)
                self.assertIn("bash-completion", names)
        self.assertIn("bash-completion", load("package_lists/base.json")["debian_packages"])

    def test_everyday_preset_and_package_agree(self):
        preset = load("presets/everyday.json")
        package = load("packages/preset_everyday.json")["package"]
        self.assertEqual(preset["package"], package["name"])
        self.assertCountEqual(preset["packages"], package["depends"])
        self.assertIn("bash-completion", package["depends"])
