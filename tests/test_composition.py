# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'platform'))
try:
    from composition_files import encoded, install_file, private_read
    from composition_policy import application_policy
    from composition_runtime import Composition, read_plan
    from karyo_profiles.credentials import LocalAccount
except ModuleNotFoundError as error:
    if error.name not in ('karyo_profiles', 'karyo_profiles.credentials'):
        raise
    raise unittest.SkipTest('Composition checks require the installed DE profile library')


def workspace(identifier, *, child=False):
    value = {'id': identifier, 'title': identifier.title(), 'password': 'separate' if child else 'none',
             'home_encryption': 'fscrypt' if child else 'none', 'on_leave': 'close' if child else 'keep',
             'workstation': False, 'applications': ['example-tool'], 'desktops': ['Main', 'Notes'],
             'application_role': 'w_' + identifier}
    if child:
        value['account'] = 'example-child'
    return value


def plan():
    return {'schema': 1, 'users': [{'id': 'owner', 'label': 'Owner', 'account': {'installer': True},
            'workspaces': [workspace('primary'), workspace('research', child=True)]}],
            'files': [{'user': 'owner', 'workspace': 'research', 'target': '.config/example/input', 'payload': 'file-0'}],
            'extensions': []}


@unittest.skipUnless(os.name == 'posix' and os.geteuid() == 0, 'Root-owned native composition files')
class CompositionTest(unittest.TestCase):
    def test_plan_protection_and_payload_scope_round_trip(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            path = root / 'plan.json'
            path.write_bytes(encoded(plan()));path.chmod(0o600)
            self.assertEqual(read_plan(root)['users'][0]['workspaces'][1]['home_encryption'], 'fscrypt')
            value = plan();value['files'][0]['workspace'] = 'unknown'
            path.write_bytes(encoded(value))
            with self.assertRaisesRegex(ValueError, 'file binding'):
                read_plan(root)

    def test_initial_home_seed_is_private_and_never_replaces_operator_data(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            home = root / 'home';home.mkdir(mode=0o700)
            account = LocalAccount('example-user', 1000, 1000, str(home), '/bin/bash')
            os.chown(home, account.uid, account.gid)
            install_file(account, '.config/example/input', b'initial')
            target = home / '.config/example/input'
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            install_file(account, '.config/example/input', b'initial')
            target.write_bytes(b'operator data')
            with self.assertRaisesRegex(ValueError, 'conflicts'):
                install_file(account, '.config/example/input', b'initial')
            self.assertEqual(target.read_bytes(), b'operator data')

    def test_actual_package_desktop_ids_define_menu_roles(self):
        value = plan()
        value['users'][0]['workspaces'][1]['applications'] = ['second-tool']
        current = {'version': 1, 'applications': {'common.desktop': ['home']}, 'autostart': {}}
        files = lambda name: ['/usr/share/applications/' + name + '.desktop', '/usr/share/doc/' + name + '/README']
        result = application_policy(value, current, files)
        self.assertEqual(result['applications']['example-tool.desktop'], ['w_primary'])
        self.assertEqual(result['applications']['second-tool.desktop'], ['w_research'])
        self.assertEqual(result['applications']['common.desktop'], ['w_primary', 'w_research'])

    def test_selected_catalog_and_explicit_hidden_launchers(self):
        value = plan();value['users'][0]['workspaces'][1]['catalog'] = 'selected'
        value['application_visibility'] = {'hidden_launchers':['upstream.desktop']}
        files = lambda name: ['/usr/share/applications/example.desktop']
        result = application_policy(value,None,files,{'applications':['unselected.desktop','example.desktop','upstream.desktop'], 'autostart':[]})
        self.assertEqual(result['applications']['unselected.desktop'],['w_primary'])
        self.assertEqual(result['applications']['example.desktop'],['w_primary','w_research'])
        self.assertEqual(result['applications']['upstream.desktop'],[])

    def test_live_session_never_applies_installed_menu_or_account_policy(self):
        from unittest.mock import patch
        import composition_runtime as runtime
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            (root/'plan.json').write_bytes(encoded(plan()))
            with patch.object(runtime, 'PLAN', root), patch.object(runtime, 'Composition') as engine, \
                    patch.object(Path, 'read_text', return_value='quiet boot=live username=visitor'):
                for operation, status in (('initialize', 0), ('configure', 1)):
                    with patch.object(sys, 'argv', ['composition', operation]):
                        self.assertEqual(runtime.main(), status)
                engine.assert_not_called()

    def test_conflicts_stop_before_state_creation(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            path = root/'plan.json'
            for names in (('.config',), ('a/b','a'), ('a','a/b'), ('.config/karyo/desktops.json',)):
                value = plan()
                value['files'] = [dict(value['files'][0], target=name) for name in names]
                path.write_bytes(encoded(value));path.chmod(0o600)
                with self.assertRaisesRegex(ValueError, 'file tree'):
                    Composition(root, root/'state', None)
                self.assertFalse((root/'state').exists())

    def test_owner_file_retry_is_bound_to_original_account(self):
        from unittest.mock import Mock, patch
        from contextlib import nullcontext
        from karyo_profiles.model import Ownership, DesktopSettings
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            value = plan();value['files'] = []
            path = root/'plan.json'
            path.write_bytes(encoded(value));path.chmod(0o600)
            home = root/'home';home.mkdir(mode=0o700);os.chown(home, 1000, 1000)
            owner = LocalAccount('example-owner', 1000, 1000, str(home), '/bin/bash')
            store, accounts = Mock(), Mock()
            store.locked.side_effect = nullcontext
            store.ownership.return_value = Ownership()
            store.settings.return_value = DesktopSettings()
            accounts.account.return_value = owner
            engine = Composition(root, root/'state', owner, store=store, accounts=accounts)
            user = engine.plan['users'][0]
            with patch.object(engine, 'prepare_home', side_effect=OSError('interrupted')):
                with self.assertRaises(OSError):engine.main_account(user)
            self.assertEqual(engine.main_account(user), owner)
            self.assertTrue((home/'.config/karyo/desktops.json').is_file())
            self.assertEqual(engine.receipt(user,user['workspaces'][0])['phase'], 'complete')

    def test_external_files_wait_for_matching_export_and_open_home(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            directory, state, seeds, home = [root/name for name in ('media','state','external','home')]
            for folder in (directory, seeds, home):
                folder.mkdir(mode=0o700)
            os.chown(home, 1000, 1000)
            value = plan()
            value['files'][0]['external'] = True
            path = directory/'plan.json'
            path.write_bytes(encoded(value));path.chmod(0o600)
            owner = LocalAccount('example-owner', 1000, 1000, str(home), '/bin/bash')
            engine = Composition(directory, state, owner)
            user = engine.plan['users'][0];child = user['workspaces'][1]
            self.assertIsNone(engine.child(user, child, owner, password='fixture'))
            self.assertFalse(engine.path(user, child).exists())
            seed = seeds/'file-0'
            seed.write_bytes(b'EXTERNAL_FIXTURE');seed.chmod(0o600)
            binding = seeds/'binding.json'
            receipt = {'schema':1, 'files':['file-0'], 'plan':'wrong'}
            binding.write_bytes(encoded(receipt));binding.chmod(0o600)
            with self.assertRaisesRegex(ValueError, 'match'):
                Composition(directory, state, owner, seed_directory=seeds)
            receipt['plan'] = engine.digest
            binding.write_bytes(encoded(receipt))
            with patch('composition_runtime.private_read', wraps=private_read) as reads:
                engine = Composition(directory, state, owner, seed_directory=seeds)
                self.assertNotIn(seed, [call.args[0] for call in reads.call_args_list])
                engine.prepare_home(user, child, owner)
                self.assertIn(seed, [call.args[0] for call in reads.call_args_list])
            self.assertEqual((home/'.config/example/input').read_bytes(), b'EXTERNAL_FIXTURE')
            for tree in (state, directory):
                self.assertFalse(any(b'EXTERNAL_FIXTURE' in p.read_bytes() for p in tree.rglob('*') if p.is_file()))

    def test_pending_creation_is_retained_and_not_adopted(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary);directory = root / 'plan';directory.mkdir()
            (directory / 'plan.json').write_bytes(encoded(plan()));(directory / 'plan.json').chmod(0o600)
            owner = LocalAccount('example-owner', 1000, 1000, '/home/example-owner', '/bin/bash')
            engine = Composition(directory, root / 'state', owner, store=object(), accounts=object())
            user = engine.plan['users'][0];child = user['workspaces'][1]
            receipt = engine.path(user, child)
            receipt.write_bytes(encoded({'schema': 1, 'plan': engine.digest, 'phase': 'pending'}));receipt.chmod(0o600)
            with self.assertRaisesRegex(ValueError, 'administrator review'):
                engine.child(user, child, owner, password='synthetic only')
            self.assertEqual(json.loads(private_read(receipt))['phase'], 'pending')
