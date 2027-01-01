# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'platform'))
try:
    from composition_files import CompositionError, encoded, install_file, private_read, publish
    from composition_policy import application_policy, apply_policy
    from composition_runtime import Composition, identity, read_plan
    from karyo_profiles.credentials import LocalAccount
except ModuleNotFoundError as error:
    if error.name not in ('karyo_profiles', 'karyo_profiles.credentials'):
        raise
    raise unittest.SkipTest('Composition checks require the installed DE profile library')


CONTAINER_SETUP = 'karyo-workstation-containers.desktop'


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

    def test_chain_policy_cannot_be_downgraded_or_applied_to_the_initial_login(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            path = root/'plan.json'
            for schema, index in [(1, 1), (2, 0), (2, None), (True, None), (2.0, 1)]:
                value = plan()
                value['schema'] = schema
                if index is not None:
                    value['users'][0]['workspaces'][index]['vpn_chain'] = dict(
                        outer='org.example.Outer', inner='org.example.Inner', exit_group='egress-1')
                path.write_bytes(encoded(value))
                path.chmod(0o600)
                with self.subTest(schema=schema, index=index), self.assertRaises(ValueError):
                    Composition(root, root/'state', None)
                self.assertFalse((root/'state').exists())

    def test_network_seeds_never_appear_as_user_files(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            seeds = root/'export'
            seeds.mkdir(mode=0o700)
            value = plan()
            value.update(schema=2, files=[])
            user = value['users'][0]
            primary, child = user['workspaces']
            child['vpn_chain'] = dict(outer='org.example.Outer', inner='org.example.Inner', exit_group='group')
            path = root/'plan.json'
            path.write_bytes(encoded(value))
            path.chmod(0o600)
            engine = Composition(root, root/'state', None)
            self.assertFalse(engine.needs_export(user, primary))
            self.assertTrue(engine.needs_export(user, child))
            self.assertIsNone(engine.child(user, child, None))
            self.assertFalse(engine.path(user, child).exists())
            name = 'chain-owner.research.json'
            binding = seeds/'binding.json'
            binding.write_bytes(encoded(dict(schema=1, files=[name], plan=engine.digest)))
            binding.chmod(0o600)
            data = seeds/name
            data.write_bytes(encoded({'schema': 1}))
            data.chmod(0o600)
            with self.assertRaises(ValueError):
                Composition(root, root/'state', None, seed_directory=seeds)
            seed = dict(schema=1, inner_sha256='a'*64, outer_sha256='b'*64,
                        links=dict(physical='10.1.0.0/30', carrier='10.1.0.4/30',
                                   applications='10.1.0.8/30', direct='10.1.0.12/30'),
                        recovery=[['tcp', '192.0.2.1', 1234]],
                        dns=dict(zone='group.test', upstream='198.51.100.4', records=[]))
            data.write_bytes(encoded(seed))
            with patch('karyo_profiles.chain_inventory.check_declarations') as packages:
                engine = Composition(root, root/'state', None, seed_directory=seeds)
                packages.assert_called_once()
            self.assertFalse(engine.needs_export(user, child))
            with patch('composition_runtime.install_file') as install:
                engine.prepare_home(user, child, 'fixture')
                install.assert_called_once_with('fixture', '.config/karyo/desktops.json', encoded(child['desktops']))
            self.assertFalse(any(b'group.test' in p.read_bytes() for p in (root/'state').rglob('*') if p.is_file()))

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

    def test_selected_workstation_keeps_container_setup_unless_hidden(self):
        self.assertTrue((Path(__file__).resolve().parents[1] / 'platform' / CONTAINER_SETUP).is_file())
        value = plan()
        spaces = value['users'][0]['workspaces']
        spaces[1].update(catalog='selected', workstation=True)
        spaces.append({**workspace('games'), 'catalog': 'selected'})
        installed = {'applications': [], 'autostart': [CONTAINER_SETUP, 'other.desktop']}
        files = lambda name: ['/etc/xdg/autostart/' + CONTAINER_SETUP if name == 'setup-package'
                              else '/usr/share/applications/' + name + '.desktop']

        def autostart(roles=None, **visibility):
            current = None if roles is None else {
                'version': 1, 'applications': {}, 'autostart': {CONTAINER_SETUP: roles}}
            return application_policy({**value, 'application_visibility': visibility},
                                      current, files, installed)['autostart']

        self.assertEqual(autostart(), {CONTAINER_SETUP: ['w_primary', 'w_research'], 'other.desktop': ['w_primary']})
        self.assertEqual(autostart(['work'])[CONTAINER_SETUP], ['w_research'])
        self.assertEqual(autostart(['home'])[CONTAINER_SETUP], ['w_primary'])
        for hidden in (autostart([]), autostart(hidden_autostart=[CONTAINER_SETUP]),
                       autostart(hidden_packages=['setup-package'])):
            self.assertEqual(hidden[CONTAINER_SETUP], [])
        spaces[1]['workstation'] = False
        self.assertEqual(autostart()[CONTAINER_SETUP], ['w_primary'])
        for space in spaces:
            space.pop('catalog', None)
        self.assertEqual(autostart(), {})

    def test_live_session_never_applies_installed_menu_or_account_policy(self):
        from unittest.mock import patch
        import composition_runtime as runtime
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            (root/'plan.json').write_bytes(encoded(plan()))
            for cmdline in ('quiet boot=live username=visitor', "boot=live label=Owner's",
                            "label=Owner's boot=live backup=Guest's", 'label=Data\\ "boot=live"'):
                with self.subTest(cmdline=cmdline), patch.object(runtime, 'PLAN', root), \
                        patch.object(runtime, 'Composition') as engine, \
                        patch.object(Path, 'read_text', return_value=cmdline + '\n'):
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

    def family(self, root):
        """An installer owner with a protected child and one independent person."""
        from contextlib import nullcontext
        from unittest.mock import Mock
        from karyo_profiles.model import Ownership
        value = plan()
        value['files'] = []
        value['users'].append({'id': 'guest', 'label': 'Guest', 'workspaces': [workspace('desk')],
                               'account': {'name': 'example-guest', 'administrator': False}})
        path = root / 'plan.json'
        path.write_bytes(encoded(value))
        path.chmod(0o600)
        accounts = []
        for uid, name in ((1000, 'example-owner'), (1001, 'example-child'), (1002, 'example-guest')):
            home = root / name
            home.mkdir(mode=0o700)
            os.chown(home, uid, uid)
            accounts.append(LocalAccount(name, uid, uid, str(home), '/bin/bash'))
        store, lookup = Mock(), Mock()
        store.locked.side_effect = nullcontext
        store.ownership.return_value = Ownership()
        lookup.account.side_effect = lambda name: next(item for item in accounts if item.name == name)
        engine = Composition(root, root / 'state', accounts[0], store=store, accounts=lookup)
        return engine, *accounts

    def test_invalid_passwords_leave_no_state_and_corrected_input_succeeds(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, guest = self.family(Path(temporary))
            people, person = engine.plan['users']
            create = {
                'research': lambda password: engine.child(people, people['workspaces'][1], owner, password=password),
                'desk': lambda password: engine.main_account(person, password=password)}
            with patch('composition_runtime.AccountProvisioner') as children, \
                    patch('composition_runtime.UserProvisioner') as users, \
                    patch('composition_runtime.PreparedUserBackend'), \
                    patch('composition_system.prepare_storage') as storage, \
                    patch.object(engine, 'finish', side_effect=lambda user, space, account, receipt: account):
                children.return_value.add.return_value = child
                users.return_value.add.return_value = guest
                for password in ('', 'a\nb', 'a\n', 'a\rb', 'a\0b', 'a'*1025, 'é'*512 + 'a', '\udcff'):
                    for user_id, space in (('owner', 'research'), ('guest', 'desk')):
                        with self.subTest(size=len(password), space=space):
                            with self.assertRaisesRegex(CompositionError, 'password must'):
                                create[space](password)
                            with self.assertRaisesRegex(CompositionError, 'password must'):
                                engine.configure(user_id, space, password)
                            self.assertEqual(list(engine.state.iterdir()), [])
                for mock in (children, users, storage):
                    mock.assert_not_called()
                password = 'é'*512
                self.assertEqual(create['research'](password), child)
                self.assertEqual(create['desk'](password), guest)
                for mock in (children, users):
                    self.assertEqual(mock.return_value.add.call_args.kwargs['password'], password)
            self.assertFalse(any(password.encode() in path.read_bytes() for path in engine.state.iterdir()))

    def test_only_a_definite_rollback_clears_the_pending_receipt(self):
        from unittest.mock import patch

        class Failure(Exception):
            def __init__(self, retained):
                self.retained = retained

        for error, kept in ((Failure(True), True), (ValueError('late'), True), (Failure(False), False)):
            with self.subTest(error=repr(error)), tempfile.TemporaryDirectory(dir='/root') as temporary:
                engine, _, _, guest = self.family(Path(temporary))
                person = engine.plan['users'][1]
                receipt = engine.path(person, person['workspaces'][0])
                with patch('composition_runtime.UserProvisioner') as users, \
                        patch('composition_runtime.PreparedUserBackend'), \
                        patch('composition_runtime.CreationError', Failure), \
                        patch.object(engine, 'finish', return_value=guest):
                    users.return_value.add.side_effect = error
                    with self.assertRaises(type(error)):
                        engine.main_account(person, password='fixture')
                    self.assertEqual(receipt.exists(), kept)
                    users.return_value.add.side_effect = None
                    users.return_value.add.return_value = guest
                    if kept:
                        with self.assertRaisesRegex(ValueError, 'administrator review'):
                            engine.main_account(person, password='fixture')
                        self.assertEqual(json.loads(private_read(receipt))['phase'], 'pending')
                        self.assertEqual(users.return_value.add.call_count, 1)
                    else:
                        self.assertEqual(engine.main_account(person, password='fixture'), guest)

    def test_existing_account_needs_no_password_and_reports_no_change(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, _, _, guest = self.family(Path(temporary))
            people, person = engine.plan['users']
            desk = person['workspaces'][0]
            self.assertTrue(engine.needs_password(person, desk))
            self.assertTrue(engine.needs_password(people, people['workspaces'][1]))
            self.assertFalse(engine.needs_password(people, people['workspaces'][0]))
            publish(engine.path(person, desk), {'schema': 1, 'plan': engine.digest, 'phase': 'complete',
                                                'account': identity(guest)})
            self.assertFalse(engine.needs_password(person, desk))
            with patch('composition_runtime.UserProvisioner') as users, patch.object(engine, 'initialize'):
                self.assertEqual(engine.configure('guest', 'desk', None),
                                 {'status': 'configured', 'uid': guest.uid, 'password_set': False})
                users.assert_not_called()

    def test_unrelated_interrupted_workspace_does_not_block_configuration_or_policy(self):
        from functools import partial
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            engine, owner, _, guest = self.family(root)
            people, person = engine.plan['users']
            primary, research = people['workspaces']
            research.update(catalog='selected', workstation=True)
            done = {'schema': 1, 'plan': engine.digest, 'phase': 'complete'}
            publish(engine.path(people, primary), {**done, 'account': identity(owner)})
            publish(engine.path(person, person['workspaces'][0]), {**done, 'account': identity(guest)})
            retained = engine.path(people, research)
            publish(retained, {**done, 'phase': 'pending', 'owner_uid': owner.uid})
            receipt = retained.read_bytes()
            publish(root / 'system.json', {'schema': 1, 'masked_services': []})
            policy = root / 'roles.json'
            original = encoded({'version': 1, 'applications': {'common.desktop': ['home']}, 'autostart': {}})
            policy.write_bytes(original)
            policy.chmod(0o644)
            local_policy = partial(apply_policy, policy_path=policy,
                                   files_for_package=lambda name: ['/usr/share/applications/' + name + '.desktop'])
            with patch('composition_policy.apply_policy', local_policy), \
                    patch('composition_policy.system_ids',
                          return_value={'applications': [], 'autostart': [CONTAINER_SETUP]}), \
                    patch('composition_runtime.AccountProvisioner') as children:
                for refused in (engine.initialize, partial(engine.configure, 'owner', 'research', None)):
                    with self.assertRaisesRegex(CompositionError, 'Interrupted workspace creation'):
                        refused()
                self.assertEqual(policy.read_bytes(), original)
                self.assertEqual(engine.configure('guest', 'desk', None), {
                    'status': 'configured', 'uid': guest.uid, 'password_set': False, 'pending_review': 1})
                children.assert_not_called()
            self.assertEqual(retained.read_bytes(), receipt)
            self.assertEqual(json.loads(policy.read_bytes())['autostart'],
                             {CONTAINER_SETUP: ['w_desk', 'w_primary', 'w_research']})

    def test_interrupted_owner_holds_its_family_and_changed_identity_is_refused(self):
        from functools import partial
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, _, guest = self.family(Path(temporary))
            people, person = engine.plan['users']
            person['workspaces'].append({**workspace('lab', child=True), 'account': 'example-lab',
                                         'password': 'none', 'home_encryption': 'none'})
            primary, desk = [engine.path(user, user['workspaces'][0]) for user in (people, person)]
            done = {'schema': 1, 'plan': engine.digest, 'phase': 'complete'}
            publish(primary, {**done, 'account': identity(owner)})
            publish(desk, {**done, 'phase': 'pending'})
            with patch('composition_runtime.AccountProvisioner') as children, \
                    patch('composition_policy.apply_policy') as policy:
                for refused in (engine.initialize, partial(engine.configure, 'guest', 'desk', None),
                                partial(engine.configure, 'guest', 'lab', None)):
                    with self.assertRaisesRegex(CompositionError, 'Interrupted user creation'):
                        refused()
                policy.assert_not_called()
                self.assertEqual(engine.configure('owner', 'primary', None)['pending_review'], 2)
                policy.assert_called_once()
                publish(desk, {**done, 'phase': 'unknown'})
                with self.assertRaisesRegex(CompositionError, 'Invalid user creation phase'):
                    engine.configure('owner', 'primary', None)
                policy.assert_called_once()
                publish(primary, {**done, 'account': {**identity(owner), 'inode': 0}})
                publish(desk, {**done, 'account': identity(guest)})
                with self.assertRaisesRegex(CompositionError, 'home identity'):
                    engine.configure('guest', 'desk', None)
                policy.assert_called_once()
                children.assert_not_called()

    def test_unsettled_installer_setup_is_passed_only_with_a_certain_owner(self):
        from unittest.mock import patch
        for case, phase in (('handler', 'seeding'), ('conflict', 'seeding'), ('settings', 'created'),
                            ('replaced', 'seeding'), ('permissions', 'seeding')):
            with self.subTest(case=case), tempfile.TemporaryDirectory(dir='/root') as temporary:
                engine, owner, child, guest = self.family(Path(temporary))
                people, person = engine.plan['users']
                primary = people['workspaces'][0]
                receipt = {'schema': 1, 'plan': engine.digest, 'phase': phase, 'account': identity(owner)}
                publish(engine.path(people, primary), receipt)
                publish(engine.path(person, person['workspaces'][0]),
                        {**receipt, 'phase': 'complete', 'account': identity(guest)})
                if case == 'handler':
                    engine.plan['extensions'].append({'user': 'owner', 'workspace': 'primary'})
                elif case == 'conflict':
                    install_file(owner, '.config/karyo/desktops.json', b'operator data')
                elif case == 'replaced':
                    engine.owner = child
                elif case == 'permissions':
                    install_file(owner, '.config/karyo/desktops.json', b'operator data')
                    (Path(owner.home) / '.config/karyo/desktops.json').chmod(0o644)
                with patch('composition_policy.apply_policy') as policy:
                    if case == 'replaced':
                        with self.assertRaisesRegex(CompositionError, 'owner identity'):
                            engine.configure('guest', 'desk', None)
                    elif case == 'permissions':
                        with self.assertRaisesRegex(CompositionError, 'file mode'):
                            engine.configure('guest', 'desk', None)
                    else:
                        self.assertEqual(engine.configure('guest', 'desk', None)['pending_review'], 2)
                    self.assertEqual(policy.called, case not in ('replaced', 'permissions'))
                self.assertEqual(engine.receipt(people, primary), receipt)

    def test_device_renumbering_keeps_only_the_same_filesystem(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from composition_policy import policy_identity
        from composition_files import filesystem_key
        import stat
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, guest = self.family(Path(temporary))
            self.settle(engine, owner, child, guest)
            path = Path(owner.home)
            disk = SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=os.makedev(8, 1))
            real = path.lstat()
            def moved(p):
                return SimpleNamespace(st_dev=disk.st_rdev, st_ino=real.st_ino, st_uid=real.st_uid,
                                       st_gid=real.st_gid, st_mode=real.st_mode, st_ctime_ns=real.st_ctime_ns)
            output = b'TYPE=ext4\nUUID=3884a613-5a11-4192-a0db-d55f69315c2d\n'
            with patch.object(Path, 'lstat', moved), patch.object(Path, 'stat', return_value=disk), \
                    patch('composition_files.subprocess.run') as probe:
                probe.return_value = SimpleNamespace(returncode=0, stdout=output)
                saved = identity(owner)
                legacy = identity(owner, legacy=True)
                policy = policy_identity(path)
                self.assertEqual(engine.verify_receipt({'account': legacy}), owner)
                disk.st_rdev = os.makedev(8, 17)
                self.assertEqual(engine.verify_receipt({'account': saved}), owner)
                self.assertEqual(policy_identity(path), policy)
                with self.assertRaisesRegex(CompositionError, 'home identity'):
                    engine.verify_receipt({'account': legacy})
                probe.return_value.stdout = output.replace(b'3884', b'3885')
                with self.assertRaisesRegex(CompositionError, 'home identity'):
                    engine.verify_receipt({'account': saved})
                self.assertNotEqual(policy_identity(path), policy)
                probe.return_value.stdout = b'TYPE=ext4\n'
                with self.assertRaisesRegex(CompositionError, 'Missing ext4'):
                    filesystem_key(disk.st_rdev)
                with self.assertRaisesRegex(CompositionError, 'storage device'):
                    filesystem_key(os.makedev(8, 33))

    def test_failed_directory_handover_is_removed_and_retried(self):
        from unittest.mock import patch
        chown = os.chown
        for failing in ('.config', 'example'):
            with self.subTest(failing=failing), tempfile.TemporaryDirectory(dir='/root') as temporary:
                home = Path(temporary)
                chown(home, 1000, 1000)
                account = LocalAccount('example-user', 1000, 1000, str(home), '/bin/bash')

                def interrupted(path, *args, **kwargs):
                    if path == failing:
                        raise OSError('interrupted')
                    chown(path, *args, **kwargs)

                with patch('composition_files.os.chown', side_effect=interrupted):
                    with self.assertRaisesRegex(OSError, 'interrupted'):
                        install_file(account, '.config/example/input', b'initial')
                self.assertEqual((home / '.config').exists(), failing == 'example')
                self.assertFalse((home / '.config/example').exists())
                install_file(account, '.config/example/input', b'initial')
                for name, mode in (('.config', 0o700), ('.config/example', 0o700), ('.config/example/input', 0o600)):
                    info = (home / name).stat()
                    self.assertEqual((info.st_uid, info.st_gid, info.st_mode & 0o777), (1000, 1000, mode))

    def test_existing_directories_are_kept_and_must_be_accessible(self):
        for uid, gid, mode, accepted in ((0, 0, 0o700, False), (0, 0, 0o750, False), (1000, 1000, 0o600, False),
                                         (0, 0, 0o755, True), (0, 1000, 0o750, True), (1000, 1000, 0o700, True)):
            with self.subTest(uid=uid, gid=gid, mode=oct(mode)), \
                    tempfile.TemporaryDirectory(dir='/root') as temporary:
                home = Path(temporary)
                os.chown(home, 1000, 1000)
                account = LocalAccount('example-user', 1000, 1000, str(home), '/bin/bash')
                existing = home / '.config'
                existing.mkdir()
                os.chown(existing, uid, gid)
                existing.chmod(mode)
                inode = existing.stat().st_ino
                if accepted:
                    install_file(account, '.config/input', b'initial')
                    self.assertEqual((existing / 'input').read_bytes(), b'initial')
                else:
                    with self.assertRaisesRegex(CompositionError, 'inaccessible'):
                        install_file(account, '.config/input', b'initial')
                    self.assertEqual(list(existing.iterdir()), [])
                info = existing.stat()
                self.assertEqual((info.st_ino, info.st_uid, info.st_gid, info.st_mode & 0o777),
                                 (inode, uid, gid, mode))

    def test_supplementary_group_takes_precedence_over_other(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            home = Path(temporary)
            os.chown(home, 1000, 1000)
            account = LocalAccount('example-user', 1000, 1000, str(home), '/bin/bash')
            parent = home / '.config'
            parent.mkdir()
            os.chown(parent, 0, 1050)
            with patch('composition_files.os.getgrouplist', return_value=[1000, 1050]) as groups:
                parent.chmod(0o701)
                with self.assertRaisesRegex(CompositionError, 'inaccessible'):
                    install_file(account, '.config/input', b'initial')
                groups.assert_called_once_with(account.name, account.gid)
                self.assertFalse((parent / 'input').exists())
                parent.chmod(0o750)
                install_file(account, '.config/input', b'initial')
                self.assertEqual((parent / 'input').read_bytes(), b'initial')

    def test_owner_replay_never_completes_over_an_inaccessible_directory(self):
        from karyo_profiles.model import DesktopSettings
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, _, _ = self.family(Path(temporary))
            engine.store.settings.return_value = DesktopSettings()
            people = engine.plan['users'][0]
            primary = people['workspaces'][0]
            receipt = {'schema': 1, 'plan': engine.digest, 'phase': 'seeding', 'account': identity(owner)}
            publish(engine.path(people, primary), receipt)
            abandoned = Path(owner.home) / '.config'
            Path(owner.home).chmod(0o600)
            with self.assertRaisesRegex(CompositionError, 'inaccessible'):
                engine.main_account(people)
            self.assertEqual(engine.receipt(people, primary), receipt)
            self.assertFalse(abandoned.exists())
            Path(owner.home).chmod(0o700)
            abandoned.mkdir(mode=0o700)
            for _ in range(2):
                with self.assertRaisesRegex(CompositionError, 'inaccessible'):
                    engine.main_account(people)
                self.assertEqual(engine.receipt(people, primary), receipt)
                self.assertEqual(abandoned.stat().st_uid, 0)
            os.chown(abandoned, owner.uid, owner.gid)
            self.assertEqual(engine.main_account(people), owner)
            self.assertEqual(engine.receipt(people, primary)['phase'], 'complete')

    def test_child_waits_for_external_files_of_its_primary(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, _ = self.family(Path(temporary))
            engine.external.add(('owner', 'primary'))
            people = engine.plan['users'][0]
            primary, research = people['workspaces']
            receipt = {'schema': 1, 'plan': engine.digest, 'phase': 'seeding', 'account': identity(owner)}
            with patch('composition_runtime.AccountProvisioner') as children:
                for previous in (None, receipt):
                    with self.subTest(previous=previous):
                        if previous:
                            publish(engine.path(people, primary), previous)
                        self.assertFalse(engine.needs_password(people, research))
                        with self.assertRaisesRegex(CompositionError, 'external file collection for the primary'):
                            engine.configure('owner', 'research', None)
                        self.assertEqual(engine.receipt(people, primary), previous)
                        self.assertIsNone(engine.receipt(people, research))
                children.assert_not_called()
            engine.seeds = Path(temporary)
            self.assertTrue(engine.needs_password(people, research))
            engine.seeds = None
            # A finished primary no longer needs the collection.
            publish(engine.path(people, primary), {**receipt, 'phase': 'complete'})
            self.assertTrue(engine.needs_password(people, research))
            with patch.object(engine, 'child', return_value=child) as create, patch.object(engine, 'initialize'):
                self.assertTrue(engine.configure('owner', 'research', 'fixture')['password_set'])
                create.assert_called_once_with(people, research, owner, password='fixture')

    def test_child_of_independent_person_reports_what_is_missing(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, _, _, _ = self.family(Path(temporary))
            person = engine.plan['users'][1]
            person['workspaces'].append({**workspace('lab', child=True), 'account': 'example-lab'})
            desk, lab = person['workspaces']
            self.assertTrue(engine.needs_password(person, desk))
            for message in ('independent person', 'external file collection for the primary'):
                self.assertFalse(engine.needs_password(person, lab))
                with self.assertRaisesRegex(CompositionError, message):
                    engine.configure('guest', 'lab', None)
                self.assertEqual(list(engine.state.iterdir()), [])
                engine.external.add(('guest', 'desk'))
            self.assertFalse(engine.needs_password(person, desk))
            publish(engine.path(person, desk), {'schema': 1, 'plan': engine.digest, 'phase': 'pending'})
            with self.assertRaisesRegex(CompositionError, 'Interrupted user creation'):
                engine.configure('guest', 'lab', 'fixture')

    def settle(self, engine, owner, child, guest):
        """Publish the receipts of a finished setup and return its mutable family mapping."""
        from unittest.mock import Mock
        people, person = engine.plan['users']
        primary, research = people['workspaces']
        done = {'schema': 1, 'plan': engine.digest, 'phase': 'complete'}
        publish(engine.path(people, primary), {**done, 'account': identity(owner)})
        publish(engine.path(people, research), {**done, 'owner_uid': owner.uid, 'account': identity(child)})
        publish(engine.path(person, person['workspaces'][0]), {**done, 'account': identity(guest)})
        owners = {owner.name: owner.name, child.name: owner.name, guest.name: guest.name}
        engine.store.ownership.return_value = Mock(owner=owners.get)
        return owners

    def receipts(self, engine):
        return {path.name: path.read_bytes() for path in engine.state.iterdir()}

    def test_existing_owner_family_is_preserved_until_it_is_migrated(self):
        from unittest.mock import Mock
        from karyo_profiles.model import DesktopSettings
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, _ = self.family(Path(temporary))
            people = engine.plan['users'][0]
            home = Path(owner.home)
            home.chmod(0o755)
            single = engine.store.ownership.return_value
            engine.store.ownership.return_value = Mock(**{'family.return_value': (owner.name, child.name)})
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, 'explicit migration'):
                    engine.main_account(people)
            self.assertEqual(self.receipts(engine), {})
            self.assertEqual((home.stat().st_mode & 0o777, list(home.iterdir())), (0o755, []))
            engine.store.save_settings.assert_not_called()
            engine.store.ownership.return_value = single
            engine.store.settings.return_value = DesktopSettings()
            self.assertEqual(engine.main_account(people), owner)
            self.assertEqual(home.stat().st_mode & 0o777, 0o700)
            self.assertEqual(engine.receipt(people, people['workspaces'][0])['phase'], 'complete')

    def test_repeated_boot_never_reseeds_or_recreates_finished_workspaces(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, guest = self.family(Path(temporary))
            self.settle(engine, owner, child, guest)
            # Later boots have no export, and users may edit or remove seeded files.
            engine.external.update({('owner', 'primary'), ('owner', 'research')})
            install_file(owner, '.config/karyo/desktops.json', b'operator data')
            before = self.receipts(engine)
            with patch('composition_runtime.AccountProvisioner') as children, \
                    patch('composition_runtime.UserProvisioner') as users, \
                    patch('composition_system.prepare_storage') as storage, \
                    patch('composition_policy.apply_policy'):
                for _ in range(2):
                    self.assertEqual(engine.initialize(), {
                        'status': 'initialized', 'pending_passwords': 0, 'pending_external': 0})
                for mock in (children, users, storage, engine.store.save_settings, engine.store.save_workspace_name):
                    mock.assert_not_called()
            self.assertEqual(self.receipts(engine), before)
            self.assertEqual((Path(owner.home) / '.config/karyo/desktops.json').read_bytes(), b'operator data')
            for account in (child, guest):
                self.assertEqual(list(Path(account.home).iterdir()), [])

    def test_changed_family_stops_a_repeated_boot(self):
        from unittest.mock import patch
        for name, parent, message in (('example-child', 'example-guest', 'workspace family changed'),
                                      ('example-guest', 'example-owner', 'became a child workspace')):
            with self.subTest(name=name), tempfile.TemporaryDirectory(dir='/root') as temporary:
                engine, *accounts = self.family(Path(temporary))
                self.settle(engine, *accounts)[name] = parent
                before = self.receipts(engine)
                with patch('composition_policy.apply_policy') as policy:
                    with self.assertRaisesRegex(CompositionError, message):
                        engine.initialize()
                    policy.assert_not_called()
                self.assertEqual(self.receipts(engine), before)

    def test_partly_seeded_owner_home_is_completed_without_replacing_files(self):
        from karyo_profiles.model import DesktopSettings
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            engine, owner, _, _ = self.family(root)
            engine.store.settings.return_value = DesktopSettings()
            people = engine.plan['users'][0]
            primary = people['workspaces'][0]
            engine.plan['files'] = [{'user': 'owner', 'workspace': 'primary', 'target': '.config/example/' + payload,
                                     'payload': payload} for payload in ('file-0', 'file-1')]
            payloads = root / 'payload'
            payloads.mkdir(mode=0o700)

            def supply(name):
                (payloads / name).write_bytes(name.encode())
                (payloads / name).chmod(0o600)

            supply('file-0')
            with self.assertRaises(FileNotFoundError):
                engine.main_account(people)
            self.assertEqual(engine.receipt(people, primary)['phase'], 'seeding')
            seeded = Path(owner.home) / '.config/example'
            inode = (seeded / 'file-0').stat().st_ino
            supply('file-1')
            self.assertEqual(engine.main_account(people), owner)
            self.assertEqual(engine.receipt(people, primary)['phase'], 'complete')
            self.assertEqual((seeded / 'file-0').stat().st_ino, inode)
            self.assertEqual({path.name: path.read_bytes() for path in seeded.iterdir()},
                             {'file-0': b'file-0', 'file-1': b'file-1'})

    def test_child_creation_is_recorded_after_storage_and_cleared_by_rollback(self):
        from unittest.mock import patch

        class RolledBack(Exception):
            retained = False

        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, _ = self.family(Path(temporary))
            people = engine.plan['users'][0]
            research = people['workspaces'][1]

            def add(*args, **options):
                self.assertEqual(engine.receipt(people, research)['phase'], 'pending')
                self.assertEqual((options['protection'], options['home_encryption']), ('separate', 'fscrypt'))
                return child

            with patch('composition_runtime.AccountProvisioner') as children, \
                    patch('composition_runtime.CreationError', RolledBack), \
                    patch('composition_system.prepare_storage') as storage, \
                    patch.object(engine, 'finish', return_value=child):
                provision = children.return_value.add
                storage.side_effect = ValueError('missing feature')
                with self.assertRaisesRegex(ValueError, 'missing feature'):
                    engine.child(people, research, owner, password='fixture')
                provision.assert_not_called()
                self.assertEqual(self.receipts(engine), {})
                storage.side_effect = None
                provision.side_effect = RolledBack
                with self.assertRaises(RolledBack):
                    engine.child(people, research, owner, password='fixture')
                self.assertEqual(self.receipts(engine), {})
                self.assertTrue(engine.needs_password(people, research))
                provision.side_effect = add
                self.assertEqual(engine.child(people, research, owner, password='fixture'), child)
                self.assertEqual(engine.receipt(people, research)['phase'], 'created')

    def test_created_child_resumes_without_reseeding_and_keeps_changed_settings(self):
        from dataclasses import replace
        from unittest.mock import patch
        from karyo_profiles.model import DesktopSettings
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            engine, owner, child, guest = self.family(Path(temporary))
            people = engine.plan['users'][0]
            research = people['workspaces'][1]
            research['workstation'] = True
            self.settle(engine, owner, child, guest)
            created = {**engine.receipt(people, research), 'phase': 'created'}
            publish(engine.path(people, research), created)
            expected = DesktopSettings(password='separate', home_encryption='fscrypt', on_leave='close',
                                       application_role='w_research', workstation=True)
            changed = replace(expected, on_leave='keep')
            # The provisioner activates the account before this setup selects the workstation role.
            saved = {child.name: replace(expected, workstation=False)}
            store = engine.store
            store.settings.side_effect = saved.get
            store.save_settings.side_effect = saved.__setitem__
            store.save_workspace_name.side_effect = OSError('interrupted')
            with patch('composition_runtime.AccountProvisioner') as children, \
                    patch.object(engine, 'prepare_home') as seed:
                with self.assertRaises(OSError):
                    engine.child(people, research, owner)
                self.assertEqual(engine.receipt(people, research), created)
                store.save_workspace_name.side_effect = None
                self.assertEqual(engine.child(people, research, owner), child)
                self.assertEqual(engine.receipt(people, research)['phase'], 'complete')
                self.assertEqual(saved[child.name], expected)
                saved[child.name] = changed
                self.assertEqual(engine.child(people, research, owner), child)
                self.assertEqual(saved[child.name], changed)
                publish(engine.path(people, research), created)
                with self.assertRaisesRegex(CompositionError, 'settings changed'):
                    engine.child(people, research, owner)
                self.assertEqual(saved[child.name], changed)
                self.assertEqual(engine.receipt(people, research), created)
                children.assert_not_called()
                seed.assert_not_called()

    def test_command_prompts_only_when_needed_and_hides_library_errors(self):
        from contextlib import redirect_stderr, redirect_stdout
        import io
        from unittest.mock import Mock, mock_open, patch
        import composition_runtime as runtime
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            (root / 'plan.json').write_bytes(encoded(plan()))
            done = {'status': 'configured', 'uid': 1002}
            for needed, stdin, answers, outcome, status, message in (
                    (False, False, [], [{**done, 'password_set': False}], 0, 'not changed'),
                    (False, True, [], [{**done, 'password_set': False}], 0, 'not changed'),
                    (True, True, [], [{**done, 'password_set': True}], 0, ''),
                    (True, False, ['fixture', 'fixture'], [{**done, 'password_set': True}], 0, ''),
                    (True, True, [], [{**done, 'password_set': True, 'pending_review': 1}], 0, 'interrupted workspaces'),
                    (True, False, ['fixture', 'other'], [], 1, 'do not match'),
                    (False, False, [], CompositionError('home mode'), 1, 'stopped: home mode'),
                    (False, False, [], ValueError('library detail'), 1, 'needs administrator review')):
                argv = ['composition', 'configure', '--user', 'guest', '--workspace', 'desk']
                if stdin:
                    argv.append('--password-stdin')
                engine = Mock()
                engine.select.return_value = ('user', 'workspace')
                engine.needs_password.return_value = needed
                engine.configure.side_effect = outcome
                output, errors = io.StringIO(), io.StringIO()
                with self.subTest(message=message), patch.object(runtime, 'PLAN', root), \
                        patch.object(runtime, 'Composition', return_value=engine), \
                        patch.object(runtime, 'LocalAccounts'), patch.object(runtime.fcntl, 'flock'), \
                        patch.object(runtime, 'open', mock_open(), create=True), \
                        patch.dict(sys.modules, owner_policy=Mock()), \
                        patch.object(Path, 'read_text', return_value="root=LABEL=Owner's quiet\n"), \
                        patch.object(runtime.getpass, 'getpass', side_effect=answers) as prompt, \
                        patch('karyo_profiles.entrypoints.read_password', return_value='fixture') as read, \
                        patch.object(sys, 'argv', argv), \
                        redirect_stdout(output), redirect_stderr(errors):
                    self.assertEqual(runtime.main(), status)
                    self.assertEqual(prompt.call_count, len(answers))
                    self.assertEqual(read.call_count, int(needed and stdin))
                    self.assertIn(message, errors.getvalue())
                    self.assertEqual('not changed' in errors.getvalue(), message == 'not changed')
                    self.assertEqual('interrupted' in errors.getvalue(), 'interrupted' in message)
                    self.assertNotIn('library detail', errors.getvalue())
                    self.assertNotIn('fixture', output.getvalue() + errors.getvalue())

    def test_mode_owner_and_identity_failures_are_distinct(self):
        with tempfile.TemporaryDirectory(dir='/root') as temporary:
            root = Path(temporary)
            engine, _, _, guest = self.family(root)
            home, receipt = Path(guest.home), {'account': identity(guest)}

            def rejected(message):
                with self.assertRaisesRegex(CompositionError, message):
                    engine.verify_receipt(receipt)

            self.assertEqual(engine.verify_receipt(receipt), guest)
            home.chmod(0o750)
            rejected('home mode')
            home.chmod(0o700)
            os.chown(home, 2000, guest.gid)
            rejected('home owner')
            os.chown(home, guest.uid, guest.gid)
            engine.accounts.account.side_effect = [LocalAccount(guest.name, 2000, guest.gid, guest.home, '/bin/bash')]
            rejected('account identity')
            engine.accounts.account.side_effect = None
            engine.accounts.account.return_value = guest
            home.rename(root / 'retained')
            home.mkdir(mode=0o700)
            os.chown(home, guest.uid, guest.gid)
            rejected('home identity')
            path = root / 'input'
            path.write_bytes(b'{}')
            path.chmod(0o640)
            with self.assertRaisesRegex(CompositionError, 'mode'):
                private_read(path)
            path.chmod(0o600)
            os.chown(path, 1000, 0)
            with self.assertRaisesRegex(CompositionError, 'owner'):
                private_read(path)


class HomeStorageTest(unittest.TestCase):
    """Run the storage preflight against simulated mounts; no command executes."""
    DEVICE = 259

    def setUp(self):
        self.mounts = [{'target': '/home', 'source': '/dev/vda3', 'fstype': 'ext4'}]
        self.features = 'Filesystem features:      has_journal extent encrypt\n'
        self.home_device = self.DEVICE
        self.prepared, self.setups, self.failing = set(), [], None

    def command(self, argv):
        return json.dumps({'filesystems': self.mounts}) if argv[0] == '/usr/bin/findmnt' else self.features

    def set_up_metadata(self, operation, filesystem, *options):
        self.assertEqual(operation, 'setup')
        self.setups.append(filesystem)
        if filesystem == self.failing:
            raise OSError('interrupted')
        self.prepared.add(filesystem)

    def prepare(self):
        import stat
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        from composition_system import prepare_storage

        def status(path):
            if str(path) == '/dev/vda3':
                return SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=self.DEVICE, st_dev=6, st_ino=1)
            return SimpleNamespace(st_dev=self.home_device, st_uid=0)

        homes = Mock()
        homes.run.side_effect = self.set_up_metadata
        with patch('composition_system.run', self.command), \
                patch.dict(sys.modules, {'karyo_profiles.encrypted_home': SimpleNamespace(EncryptedHomes=homes)}), \
                patch.multiple(Path, stat=status, exists=lambda path: str(path.parent) in self.prepared,
                               is_symlink=lambda path: False, is_dir=lambda path: True):
            prepare_storage()

    def test_shared_and_separate_home_layouts_are_set_up_only_once(self):
        for target, expected in (('/', ['/']), ('/home', ['/', '/home'])):
            with self.subTest(target=target):
                self.mounts[0]['target'] = target
                self.prepared.clear()
                self.setups.clear()
                for _ in range(2):
                    self.prepare()
                    self.assertEqual(self.setups, expected)

    def test_interrupted_setup_continues_with_the_missing_filesystem(self):
        self.failing = '/home'
        with self.assertRaises(OSError):
            self.prepare()
        self.failing = None
        self.setups.clear()
        self.prepare()
        self.assertEqual(self.setups, ['/home'])

    def test_unsupported_or_ambiguous_storage_is_refused_before_setup(self):
        from unittest.mock import patch
        for change, message in (
                ({'mounts': self.mounts * 2}, 'ext4 home filesystem'),
                ({'mounts': [{**self.mounts[0], 'fstype': 'btrfs'}]}, 'ext4 home filesystem'),
                ({'mounts': [{**self.mounts[0], 'source': 'overlay'}]}, 'real mounted block device'),
                ({'home_device': self.DEVICE + 1}, 'device identity changed'),
                ({'features': 'Filesystem features:      has_journal extent\n'}, 'encryption support'),
                ({'features': ''}, 'encryption support')):
            with self.subTest(change=change), patch.multiple(self, **change):
                with self.assertRaisesRegex(ValueError, message):
                    self.prepare()
                self.assertEqual(self.setups, [])


@unittest.skipUnless(os.name == 'posix' and os.geteuid() == 0, 'Root-owned native composition files')
class InterruptedPolicyTest(unittest.TestCase):
    PREVIOUS = {'version': 1, 'applications': {'common.desktop': ['home']}, 'autostart': {}}
    EDITED = {'version': 1, 'applications': {'common.desktop': []}, 'autostart': {}}

    def setUp(self):
        from unittest.mock import patch
        temporary = tempfile.TemporaryDirectory(dir='/root')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.policy = self.root / 'roles.json'
        self.policy.write_bytes(encoded(self.PREVIOUS))
        self.policy.chmod(0o644)
        self.receipt = self.root / 'policy.json'
        publish(self.root / 'system.json', {'schema': 1, 'masked_services': ['example.service']})
        # Patch only this module. The filesystem probe also invokes subprocess
        # on real block devices, unlike an overlay-backed test container.
        runner = patch('composition_policy.subprocess')
        self.run_mask = runner.start().run
        self.addCleanup(runner.stop)

    def apply(self, digest='plan', suffix=''):
        apply_policy(plan(), self.root, self.root, digest, policy_path=self.policy,
                     files_for_package=lambda name: ['/usr/share/applications/' + name + suffix + '.desktop'])

    def interrupt_write(self):
        from unittest.mock import patch
        with patch('composition_policy.atomic_write', side_effect=OSError('interrupted')):
            with self.assertRaises(OSError):
                self.apply()
        self.assertEqual(self.phase(), 'pending')
        self.assertEqual(self.policy.read_bytes(), encoded(self.PREVIOUS))

    def interrupt_mask(self):
        self.run_mask.side_effect = OSError('interrupted')
        with self.assertRaises(OSError):
            self.apply()
        self.run_mask.side_effect = None
        self.run_mask.reset_mock()
        self.assertEqual(self.phase(), 'written')

    def phase(self):
        return json.loads(private_read(self.receipt))['phase']

    def assert_rejected(self, message, **changes):
        policy, receipt = self.policy.read_bytes(), self.receipt.read_bytes()
        with self.assertRaisesRegex(CompositionError, message):
            self.apply(**changes)
        self.assertEqual((self.policy.read_bytes(), self.receipt.read_bytes()), (policy, receipt))
        self.run_mask.assert_not_called()

    def test_missed_write_is_retried_and_completed_policy_keeps_edits(self):
        self.interrupt_write()
        self.apply()
        self.assertEqual(self.phase(), 'complete')
        value = json.loads(self.policy.read_bytes())
        self.assertEqual(value['applications']['common.desktop'], ['w_primary', 'w_research'])
        self.assertIn('example-tool.desktop', value['applications'])
        self.policy.write_bytes(encoded(self.EDITED))
        self.apply()
        self.assertEqual(self.policy.read_bytes(), encoded(self.EDITED))

    def test_written_policy_resumes_without_a_second_write(self):
        from unittest.mock import patch
        self.interrupt_mask()
        written = json.loads(private_read(self.receipt))
        for phase in ('written', 'pending'):
            with self.subTest(phase=phase):
                publish(self.receipt, {**written, 'phase': phase})
                self.run_mask.reset_mock()
                with patch('composition_policy.atomic_write') as write:
                    self.apply()
                    write.assert_not_called()
                self.run_mask.assert_called_once()
                self.assertEqual(self.phase(), 'complete')

    def test_manual_edits_after_interruption_are_preserved(self):
        self.interrupt_write()
        self.policy.write_bytes(encoded(self.EDITED))
        self.assert_rejected('edited')
        replacement = self.root / 'restored.json'
        replacement.write_bytes(encoded(self.PREVIOUS))
        replacement.replace(self.policy)
        self.assert_rejected('edited')

    def test_restoring_previous_policy_after_write_requires_review(self):
        self.interrupt_mask()
        for value in (self.EDITED, self.PREVIOUS):
            self.policy.write_bytes(encoded(value))
            self.assert_rejected('edited')

    def test_missing_original_or_invalid_receipt_cannot_authorize_overwrite(self):
        from unittest.mock import patch
        self.policy.unlink()
        with patch('composition_policy.atomic_write', side_effect=OSError('interrupted')):
            with self.assertRaises(OSError):
                self.apply()
        for value in (json.loads(private_read(self.receipt)), None, []):
            publish(self.receipt, value)
            before = self.receipt.read_bytes()
            with self.assertRaisesRegex(CompositionError, 'administrator review'):
                self.apply()
            self.assertFalse(self.policy.exists())
            self.assertEqual(self.receipt.read_bytes(), before)
            self.run_mask.assert_not_called()

    def test_changed_or_unrecorded_inputs_are_rejected(self):
        self.interrupt_write()
        self.assert_rejected('another plan', digest='other')
        self.assert_rejected('cannot be verified', suffix='-updated')
        publish(self.root / 'system.json', {'schema': 1, 'masked_services': []})
        self.assert_rejected('cannot be verified')
        publish(self.root / 'system.json', {'schema': 1, 'masked_services': ['example.service']})
        value = json.loads(private_read(self.receipt))
        del value['generated']
        publish(self.receipt, value)
        self.assert_rejected('cannot be verified')
