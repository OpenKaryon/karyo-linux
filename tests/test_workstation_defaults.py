# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import nullcontext, redirect_stdout
from dataclasses import dataclass
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

PLATFORM = Path(__file__).parents[1] / 'platform'


@dataclass(frozen=True)
class Settings:
    workstation: bool = False
    password: str = 'none'


class CreationError(RuntimeError):
    retained = False


class PowerLoss(BaseException):
    """End a run where no error handler can react."""


# Model only the DE interfaces used here; the installed library is not required.
modules = {'karyo_profiles': SimpleNamespace(),
           'karyo_profiles.model': SimpleNamespace(DesktopSettings=Settings, root_file=Path.read_bytes),
           'karyo_profiles.provision': SimpleNamespace(AccountProvisioner=None, CreationError=CreationError),
           'karyo_profiles.storage': SimpleNamespace(ConfigStore=None)}
spec = importlib.util.spec_from_file_location('workstation_defaults', PLATFORM / 'workstation_defaults.py')
defaults = importlib.util.module_from_spec(spec)
with patch.dict(sys.modules, modules), patch.object(sys, 'path', [str(PLATFORM), *sys.path]):
    spec.loader.exec_module(defaults)


class FakeFamily:
    """Store and provisioner sharing one mutable desktop family."""
    def __init__(self, *members):
        self.members = members
        self.saved = {}
        self.added = []
        self.backend = SimpleNamespace(accounts=SimpleNamespace(
            account=lambda name: SimpleNamespace(name=name, uid=1001)))

    def locked(self):
        return nullcontext()

    def ownership(self):
        return SimpleNamespace(family=lambda name: self.members, owner=lambda name: 'firstowner')

    def settings(self, name):
        return self.saved.get(name, Settings())

    def save_settings(self, name, value):
        self.saved[name] = value

    def add(self, uid, label, *, protection, workstation=False):
        self.added.append((uid, label, protection))
        # The DE saves the new settings before it activates the account.
        self.saved['work'] = Settings(workstation=workstation)
        self.members += ('work',)
        return SimpleNamespace(name='work', uid=1001)


class WorkstationDefaultsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / 'workstation.json'
        self.owner = SimpleNamespace(pw_name='firstowner', pw_uid=1000)

    def initialize(self, family):
        return defaults.initialize(self.owner, family, family, self.state)

    def write(self, **receipt):
        self.state.write_text(json.dumps({'schema': 1, 'owner_uid': 1000, **receipt}))

    def phase(self):
        return json.loads(self.state.read_text())['phase']

    def interrupt(self, family, phase):
        """Lose power just before the receipt would reach this phase."""
        publish = defaults.publish

        def stop(path, value):
            if value['phase'] == phase:
                raise PowerLoss
            publish(path, value)

        with patch.object(defaults, 'publish', stop), self.assertRaises(PowerLoss):
            self.initialize(family)

    def assert_closed(self, family, message):
        """A refused retry changes nothing, however often it is repeated."""
        before = self.state.read_bytes(), family.members, dict(family.saved), list(family.added)
        for _ in range(2):
            with self.assertRaisesRegex(ValueError, message):
                self.initialize(family)
        self.assertEqual((self.state.read_bytes(), family.members, family.saved, family.added), before)

    def test_interruption_before_the_created_receipt_keeps_the_preset(self):
        family = FakeFamily('firstowner')
        self.interrupt(family, 'created')
        self.assertEqual(self.phase(), 'pending')
        self.assertEqual(family.members, ('firstowner', 'work'))
        self.assertEqual(family.saved, {'work': Settings(workstation=True)})
        self.assert_closed(family, 'administrator review')
        self.assertEqual(len(family.added), 1)

    def test_pending_receipt_never_adds_adopts_or_resets_an_account(self):
        for members in (('firstowner',), ('firstowner', 'work'), ('firstowner', 'personal')):
            with self.subTest(members=members):
                self.write(phase='pending')
                family = FakeFamily(*members)
                self.assert_closed(family, 'administrator review')
                self.assertEqual((family.added, family.saved), ([], {}))

    def test_first_run_respects_changes_made_immediately_after_activation(self):
        family = FakeFamily('firstowner')
        publish = defaults.publish

        def change(path, value):
            if value['phase'] == 'created':
                family.saved['work'] = Settings()
            publish(path, value)

        with patch.object(defaults, 'publish', change):
            self.initialize(family)
        self.assertEqual(self.phase(), 'complete')
        self.assertEqual(family.saved['work'], Settings())

    def test_created_receipt_completes_once_and_keeps_later_choices(self):
        for later in (Settings(workstation=True), Settings(), Settings(password='separate')):
            with self.subTest(later=later):
                self.state.unlink(missing_ok=True)
                family = FakeFamily('firstowner')
                self.interrupt(family, 'complete')
                self.assertEqual(self.phase(), 'created')
                family.saved['work'] = later
                self.assertIn('initialized', self.initialize(family))
                self.assertEqual(self.phase(), 'complete')
                self.assertIn('retained', self.initialize(family))
                self.assertEqual(family.saved, {'work': later})
                self.assertEqual(len(family.added), 1)

    def test_created_receipt_of_an_earlier_release_still_gets_the_preset(self):
        earlier = {'phase': 'created', 'child': 'work', 'child_uid': 1001}
        family = FakeFamily('firstowner', 'work')
        self.write(**earlier)
        self.assertIn('initialized', self.initialize(family))
        self.assertEqual(self.phase(), 'complete')
        self.assertEqual(family.saved, {'work': Settings(workstation=True)})
        self.write(**earlier)
        family.saved['work'] = Settings(password='separate')
        self.assert_closed(family, 'settings changed')
        self.assertEqual(family.added, [])

    def test_unrelated_account_never_replaces_the_captured_one(self):
        for members, message in ((('firstowner', 'work'), 'identity changed'),
                                 (('firstowner', 'personal'), 'no longer')):
            with self.subTest(members=members):
                # The fake account database reports UID 1001 for every name.
                self.write(phase='created', child='work', child_uid=1002, workstation=True)
                family = FakeFamily(*members)
                self.assert_closed(family, message)
                self.assertEqual((family.added, family.saved), ([], {}))

    def test_populated_family_stays_skipped_after_admin_removal(self):
        family = FakeFamily('firstowner', 'existing')
        self.assertIn('not applied', self.initialize(family))
        before = self.state.read_bytes()
        self.assertEqual(json.loads(before), {'schema': 1, 'owner_uid': 1000, 'phase': 'skipped'})
        family.members = ('firstowner',)
        self.assertIn('retained', self.initialize(family))
        self.assertEqual((family.added, family.saved), ([], {}))
        self.assertEqual(self.state.read_bytes(), before)

    def test_fresh_family_gets_one_work_user_even_after_its_removal(self):
        family = FakeFamily('firstowner')
        self.assertIn('initialized', self.initialize(family))
        self.assertEqual(json.loads(self.state.read_text())['phase'], 'complete')
        self.assertEqual(family.saved, {'work': Settings(workstation=True)})
        family.members = ('firstowner',)
        self.assertIn('retained', self.initialize(family))
        self.assertEqual(family.added, [(1000, 'Work', 'none')])

    def test_only_a_definite_rollback_allows_another_creation(self):
        for retained in (False, True):
            with self.subTest(retained=retained):
                self.state.unlink(missing_ok=True)
                family = FakeFamily('firstowner')
                error = CreationError('fixture')
                error.retained = retained
                with patch.object(family, 'add', side_effect=error), self.assertRaises(CreationError):
                    self.initialize(family)
                if retained:
                    self.assertEqual(self.phase(), 'pending')
                    self.assert_closed(family, 'administrator review')
                else:
                    self.assertFalse(self.state.exists())
                    self.assertIn('initialized', self.initialize(family))
                    self.assertEqual(len(family.added), 1)

    def test_unwritable_intent_creates_no_account_and_can_be_retried(self):
        family = FakeFamily('firstowner')
        with patch.object(defaults.os, 'replace', side_effect=OSError('full')), self.assertRaises(OSError):
            self.initialize(family)
        self.assertEqual(list(self.state.parent.iterdir()), [])
        self.assertEqual((family.members, family.added, family.saved), (('firstowner',), [], {}))
        self.assertIn('initialized', self.initialize(family))
        self.assertEqual(self.phase(), 'complete')

    def test_intent_of_another_owner_or_format_is_never_reused(self):
        for receipt in ({'owner_uid': 1001, 'phase': 'complete'}, {'owner_uid': 1001, 'phase': 'skipped'},
                        {'schema': 2, 'phase': 'created', 'child': 'work', 'child_uid': 1001}):
            with self.subTest(receipt=receipt):
                self.write(**receipt)
                family = FakeFamily('firstowner', 'work')
                self.assert_closed(family, 'administrator migration')
                self.assertEqual((family.added, family.saved), ([], {}))
        self.state.write_text('[]\n')
        self.assert_closed(FakeFamily('firstowner'), 'Invalid workstation intent')

    def test_unfinished_first_boot_setup_never_blocks_the_required_login_unit(self):
        # LightDM requires the prepare unit, so its optional steps must ignore failure.
        self.assertIn('Requires=karyo-linux-prepare.service', (PLATFORM / 'lightdm.conf').read_text().splitlines())
        for name in ('composition_prepare.conf', 'workstation_prepare.conf'):
            with self.subTest(name=name):
                commands = [line for line in (PLATFORM / name).read_text().splitlines() if line.startswith('Exec')]
                self.assertEqual(len(commands), 1)
                self.assertTrue(commands[0].startswith('ExecStartPost=-/usr/sbin/'))

    def test_label_punctuation_keeps_boot_mode_and_live_username(self):
        with patch.object(defaults, 'CONFIG', self.state), \
                patch.object(defaults, 'account', side_effect=lambda name: name):
            for cmdline, name in (("boot=live username=visitor label=Owner's", 'visitor'),
                                  ('label=Data\\ boot=live username="visitor"', 'visitor'),
                                  ("label=Owner's boot=live backup=Guest's", 'user')):
                with self.subTest(cmdline=cmdline), patch.object(Path, 'read_text', return_value=cmdline + '\n'):
                    self.assertEqual(defaults.owner_account(), name)
            for cmdline in ("root=LABEL=Owner's quiet", 'label="Owner boot=live" quiet'):
                with self.subTest(cmdline=cmdline), patch.object(Path, 'read_text', return_value=cmdline + '\n'), \
                        self.assertRaisesRegex(ValueError, 'not been configured'):
                    defaults.owner_account()

    def test_configured_owner_precedes_live_arguments(self):
        self.state.touch()
        with patch.object(defaults, 'CONFIG', self.state), \
                patch.object(defaults, 'account', side_effect=lambda name: name), \
                patch.object(defaults, 'read_owner', return_value='firstowner'), \
                patch.object(Path, 'read_text', return_value='boot=live username=visitor\n'):
            self.assertEqual(defaults.owner_account(), 'firstowner')

    def test_declarative_plan_precedes_the_demonstration_preset(self):
        with patch.object(defaults.sys, 'argv', ['karyo-linux-workstation', 'initialize']), \
                patch.object(defaults.os, 'geteuid', return_value=0), \
                patch.object(Path, 'exists', return_value=True), \
                patch.object(defaults, 'initialize') as initialize, \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(defaults.main(), 0)
        initialize.assert_not_called()
        self.assertIn('Declarative composition selected', output.getvalue())
