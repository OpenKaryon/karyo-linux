# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / 'boot'), str(root / 'platform')]
from boot_palette_reader import appearance
from boot_palette_sync import CHOOSER, automatic, owner_theme, selection, owner_has_process, synchronize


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
        with patch('boot_palette_sync.private_read', return_value='KARYO_BOOT_APPEARANCE=manual\n'):
            self.assertIn('disabled', synchronize('sync'))
            for operation in ('factory', 'confirm'):
                with self.assertRaisesRegex(ValueError, 'automatic'):
                    synchronize(operation)


class OwnerSession(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.present = Path(temporary.name)
        self.absent = self.present / 'absent'
        self.processes = self.present / 'proc';self.processes.mkdir()
        self.owner = SimpleNamespace(pw_uid=os.geteuid(), pw_gid=os.getegid(), pw_dir=temporary.name)
        self.replace('PROCESSES', self.processes)
        self.replace('CONFIG', self.present)
        self.replace('read_owner', return_value='firstowner')
        self.account = self.replace('account', return_value=self.owner)
        self.reader = self.replace('subprocess.run', return_value=SimpleNamespace(
            returncode=0, stdout='{"scheme": "dark", "accent": "moss"}'))

    def replace(self, name, *value, **options):
        patcher = patch('boot_palette_sync.' + name, *value, **options)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_only_a_process_of_the_owner_counts(self):
        (self.processes / 'sys').mkdir()
        (self.processes / '40').symlink_to('ended')
        self.assertFalse(owner_has_process(self.owner))
        (self.processes / '41').mkdir()
        self.assertTrue(owner_has_process(self.owner))
        self.assertFalse(owner_has_process(SimpleNamespace(pw_uid=self.owner.pw_uid + 1)))

    def test_reader_never_runs_before_the_owner_signs_in(self):
        for config, cmdline, name in ((self.present, 'quiet', 'firstowner'),
                                      (self.absent, 'boot=live username=visitor', 'visitor')):
            with self.subTest(name=name), patch('boot_palette_sync.CONFIG', config), \
                    patch.object(Path, 'read_text', return_value=cmdline):
                self.assertIsNone(owner_theme())
                self.account.assert_called_with(name)
                self.reader.assert_not_called()

    def test_reader_runs_under_the_owner_identity(self):
        (self.processes / '41').mkdir()
        self.assertEqual(owner_theme(), 'karyo-dark-moss')
        options = self.reader.call_args.kwargs
        self.assertEqual((options['user'], options['group'], options['extra_groups']),
                         (self.owner.pw_uid, self.owner.pw_gid, []))

    def test_waiting_for_the_owner_changes_no_boot_state(self):
        with patch('boot_palette_sync.private_read', side_effect=('KARYO_BOOT_APPEARANCE=auto\n', 'karyo\n')), \
                patch('boot_palette_sync.MARKER', self.present), patch('boot_palette_sync.STATUS', self.absent), \
                patch('boot_palette_sync.run', return_value='karyo') as run, \
                patch('boot_palette_sync.publish') as publish:
            self.assertIn('Waiting', synchronize('sync'))
        run.assert_called_once_with([CHOOSER])
        publish.assert_not_called()
        self.reader.assert_not_called()
