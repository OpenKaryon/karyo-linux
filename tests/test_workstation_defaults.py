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


class CreationError(RuntimeError):
    retained = False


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

    def add(self, uid, label, *, protection):
        self.added.append((uid, label, protection))
        self.members += ('work',)
        return SimpleNamespace(name='work', uid=1001)


class WorkstationDefaultsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / 'workstation.json'
        self.owner = SimpleNamespace(pw_name='firstowner', pw_uid=1000)

    def initialize(self, family):
        return defaults.initialize(self.owner, family, family, self.state)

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

    def test_declarative_plan_precedes_the_demonstration_preset(self):
        with patch.object(defaults.sys, 'argv', ['karyo-linux-workstation', 'initialize']), \
                patch.object(defaults.os, 'geteuid', return_value=0), \
                patch.object(Path, 'exists', return_value=True), \
                patch.object(defaults, 'initialize') as initialize, \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(defaults.main(), 0)
        initialize.assert_not_called()
        self.assertIn('Declarative composition selected', output.getvalue())
