# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from types import SimpleNamespace
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from owner_policy import account, set_owner, prepare_login


class OwnerPolicyTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name)/'policy/owner.json'
        self.lookup = lambda name: SimpleNamespace(pw_uid=1003, pw_name=name)

    def check_login(self, cases):
        for cmdline, expected in cases:
            with self.subTest(cmdline=cmdline), patch.object(Path, 'read_text', return_value=cmdline + '\n'), \
                    patch('owner_policy.account'), patch('owner_policy.read_owner', return_value='firstowner'), \
                    patch('owner_policy.subprocess.run') as run:
                prepare_login()
                run.assert_called_with(['/usr/bin/karyo-main-login', 'enable', *expected], check=True)

    def test_only_installed_login_includes_registered_families(self):
        self.check_login([('quiet', ['firstowner', '--include-families']),
                          ('boot=live username=visitor', ['visitor'])])

    def test_label_punctuation_keeps_login_mode_and_live_username(self):
        installed, visitor = ['firstowner', '--include-families'], ['visitor']
        self.check_login([
            ("root=LABEL=Owner's quiet", installed),
            ("root=LABEL=Owner\\'s quiet", installed),
            ('bo"ot"=live username=visitor', installed),
            ('boot=li"ve" username=visitor', installed),
            ('boot="live" username="visitor"', visitor),
            ('label=15" quiet', installed),
            ('label="Owner boot=live" quiet', installed),
            ("boot=live username=visitor label=Owner's", visitor),
            ("label=Owner's boot=live username=visitor backup=Guest's", visitor),
            ('label=Data\\ boot=live username=visitor', visitor),
            ('label="Data disk\\" "boot=live" username="visitor"', visitor),
            ('boot=live username=first live-config.username=visitor', visitor),
            ("boot=live label=Owner's", ['user'])])

    def initial(self, name):
        # Model the root-owned target on an ordinary test runner. Real package
        # installation/chroot activation remains a separate native observation.
        original = Path.lstat
        def metadata(path):
            info = original(path)
            return SimpleNamespace(st_mode=info.st_mode, st_uid=0)
        with patch.object(Path, 'lstat', metadata):
            return set_owner(name, self.path, self.lookup)

    def test_initial_owner_is_real_input_not_a_fixed_uid_or_password(self):
        self.assertTrue(self.initial('firstowner'))
        self.assertEqual(json.loads(self.path.read_text()), {'schema': 1, 'owner': 'firstowner'})
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)

    def test_repeated_package_configuration_keeps_owner_bytes(self):
        self.initial('firstowner');before=self.path.read_bytes()
        reader=lambda path: json.loads(path.read_text())['owner']
        self.assertFalse(set_owner('firstowner',self.path,self.lookup,reader))
        self.assertEqual(self.path.read_bytes(),before)

    def test_another_owner_requires_a_deliberate_migration(self):
        self.initial('firstowner');before=self.path.read_bytes()
        reader=lambda path: json.loads(path.read_text())['owner']
        with self.assertRaisesRegex(ValueError, 'migration'):
            set_owner('otherowner',self.path,self.lookup,reader)
        self.assertEqual(self.path.read_bytes(),before)
