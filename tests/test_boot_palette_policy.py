# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import io
import json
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
from boot_palette_sync import CHOOSER, automatic, main, owner_theme, selection, owner_has_process, synchronize

MOSS = 'karyo-dark-moss'
# Synthetic states in which a scheduled run has nothing to change.
IDLE = (('disabled automatic', {'policy': 'manual'}),
        ('Preserved administrator', {'theme': 'text'}),
        ('already synchronized', {'theme': MOSS, 'marker': MOSS,
                                  'status': {'phase': 'complete', 'desired': MOSS}}),
        ('three failed attempts', {'theme': MOSS, 'marker': MOSS,
                                   'status': {'phase': 'pending', 'desired': MOSS, 'attempts': 3}}),
        ('Waiting for a Home owner', {'signed_in': False}))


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
        self.assertTrue(automatic("KARYO_BOOT_APPEARANCE='auto' # shell syntax\n"))
        self.assertTrue(automatic('KARYO_BOOT_APPEARANCE=auto\n'))
        self.assertFalse(automatic('KARYO_BOOT_APPEARANCE=manual\n'))
        self.assertFalse(automatic('KARYO_BOOT_APPEARANCE="auto extra"\n'))
        self.assertFalse(automatic('KARYO_BOOT_APPEARANCE=\n'))
        self.assertFalse(automatic('  export\tKARYO_BOOT_APPEARANCE="manual" # local choice'))
        self.assertTrue(automatic('KARYO_BOOT_APPEARANCE=manual\nexport KARYO_BOOT_APPEARANCE=auto'))

    def test_factory_confirmation_requires_adopted_automatic_policy(self):
        with patch('boot_palette_sync.private_read', return_value='KARYO_BOOT_APPEARANCE=manual\n'):
            self.assertIn('disabled', synchronize('sync'))
            for operation in ('factory', 'confirm'):
                with self.assertRaisesRegex(ValueError, 'automatic'):
                    synchronize(operation)


class OwnerFixture(unittest.TestCase):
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


class OwnerSession(OwnerFixture):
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

    def test_label_punctuation_keeps_the_owner_and_boot_mode(self):
        (self.processes / '41').mkdir()
        for config, cmdline, name, live in (
                (self.present, "root=LABEL=Owner's quiet", 'firstowner', False),
                (self.present, 'label="Owner boot=live" quiet', 'firstowner', False),
                (self.absent, "boot=live username=visitor label=Owner's", 'visitor', True),
                (self.absent, "label=Owner's boot=live username=visitor backup=Guest's", 'visitor', True),
                (self.absent, 'label=Data\\ boot=live username="visitor"', 'visitor', True)):
            with self.subTest(cmdline=cmdline), patch('boot_palette_sync.CONFIG', config), \
                    patch.object(Path, 'read_text', return_value=cmdline + '\n'), \
                    patch.object(Path, 'is_file', return_value=True), \
                    patch('boot_palette_sync.private_read', side_effect=('KARYO_BOOT_APPEARANCE=auto\n', 'karyo\n')), \
                    patch('boot_palette_sync.MARKER', self.present), patch('boot_palette_sync.STATUS', self.absent), \
                    patch('boot_palette_sync.run', side_effect=('karyo', '', 'karyo-dark-moss', '')) as run, \
                    patch('boot_palette_sync.confirm') as confirm, patch('boot_palette_sync.publish'):
                self.assertIn('live overlay' if live else 'initramfs confirmed', synchronize('sync'))
                self.account.assert_called_with(name)
                self.assertEqual((run.call_count, confirm.called), (3, False) if live else (4, True))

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


class ScheduledSync(OwnerFixture):
    """Drive the entry point over synthetic root state; commands and locks are mocked."""
    def setUp(self):
        super().setUp()
        self.policy, self.marker, self.status = (self.present / name for name in ('policy', 'marker', 'status'))
        self.replace('POLICY', self.policy)
        self.replace('MARKER', self.marker)
        self.replace('STATUS', self.status)
        # Model root ownership on an ordinary test runner.
        actual = os.fstat
        self.replace('os.fstat', lambda fd: SimpleNamespace(
            st_mode=actual(fd).st_mode & ~0o022, st_uid=0, st_size=actual(fd).st_size))
        self.replace('os.geteuid', return_value=0)
        self.replace('Path.read_text', return_value='quiet')
        self.replace('Path.is_file', return_value=True)
        self.replace('run', self.command)
        self.replace('publish', self.publish)
        self.replace('transaction', self.transaction)
        self.confirm = self.replace('confirm')
        self.locked = False
        self.arrange()

    def arrange(self, policy='auto', theme='karyo', marker='karyo', status=None, signed_in=True):
        self.policy.write_text('KARYO_BOOT_APPEARANCE=' + policy + '\n')
        self.marker.write_text(marker + '\n')
        self.status.write_text(json.dumps(status or {}))
        self.theme = theme
        process = self.processes / '41'
        if process.exists():
            process.rmdir()
        if signed_in:
            process.mkdir()

    def changed(self, target):
        self.assertTrue(self.locked, target)
        self.changes.append(target)

    def command(self, argv, timeout=30):
        if argv != [CHOOSER]:
            self.changed(argv)
            if argv[0] == CHOOSER:
                self.theme = argv[1]
        return self.theme

    def publish(self, path, data):
        self.changed(path)
        path.write_text(data)

    @contextmanager
    def transaction(self):
        self.locks += 1
        if self.meanwhile:
            self.arrange(**self.meanwhile)
        self.locked = True
        try:
            yield
        finally:
            self.locked = False

    def execute(self, operation='sync', meanwhile=None):
        # The meanwhile state lands between the unlocked check and the locks.
        self.meanwhile, self.locks, self.changes = meanwhile, 0, []
        output = io.StringIO()
        with patch.object(sys, 'argv', ['karyo-linux-boot-palette', operation]), \
                redirect_stdout(output), redirect_stderr(output):
            code = main()
        return code, output.getvalue()

    def test_missing_policy_matches_the_installed_automatic_default(self):
        self.policy.unlink()
        for operation, message in (('sync', 'initramfs confirmed'), ('factory', 'Factory palette selected'),
                                   ('confirm', 'present in generated')):
            with self.subTest(operation=operation):
                code, output = self.execute(operation)
                self.assertIn(message, output)
                self.assertEqual((code, self.locks), (0, 1))

    def test_invalid_policy_is_neither_missing_nor_an_opt_out(self):
        for value in ('auto extra', ' auto', '"auto', None):
            with self.subTest(value=value):
                if value is None:  # A dangling link is present, unlike a missing file.
                    self.policy.unlink();self.policy.symlink_to(self.absent)
                else:
                    self.arrange(policy=value)
                code, output = self.execute()
                self.assertIn('remains pending', output)
                self.assertEqual((code, self.locks, self.changes), (1, 0, []))

    def test_idle_runs_never_take_the_package_locks(self):
        for message, state in IDLE:
            with self.subTest(message):
                self.arrange(**state)
                code, output = self.execute()
                self.assertIn(message, output)
                self.assertEqual((code, self.locks, self.changes), (0, 0, []))

    def test_due_change_is_checked_again_under_the_locks(self):
        for message, state in IDLE:
            with self.subTest(message):
                self.arrange()
                code, output = self.execute(meanwhile=state)
                self.assertIn(message, output)
                self.assertEqual((code, self.locks, self.changes), (0, 1, []))

    def test_reader_is_not_started_again_after_the_owner_leaves(self):
        self.assertIn('Waiting', self.execute(meanwhile={'signed_in': False})[1])
        self.reader.assert_called_once()

    def test_interrupted_selection_resumes_within_the_retry_bound(self):
        self.arrange(theme=MOSS, status={'phase': 'pending', 'previous': 'karyo', 'desired': MOSS, 'attempts': 1})
        self.confirm.side_effect = ValueError('Synthetic unconfirmed initramfs')
        self.assertEqual([(self.execute()[0], self.locks) for _ in range(3)], [(1, 1), (1, 1), (0, 0)])
        state = json.loads(self.status.read_bytes())
        self.assertEqual((state['phase'], state['attempts']), ('pending', 3))
        self.assertEqual(self.marker.read_bytes(), b'karyo-dark-moss\n')

    def test_busy_locks_defer_a_change_without_spending_a_retry(self):
        self.replace('transaction', side_effect=BlockingIOError)
        code, output = self.execute()
        self.assertIn('deferred', output)
        self.assertEqual((code, self.changes), (0, []))
