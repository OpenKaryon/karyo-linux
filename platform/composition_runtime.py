# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply a generated composition through the maintained DE account APIs."""
import argparse
from dataclasses import replace
import fcntl
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

from karyo_profiles.credentials import LocalAccounts
from karyo_profiles.management import UserProvisioner
from karyo_profiles.model import DesktopSettings
from karyo_profiles.provision import AccountProvisioner, CreationError, LocalBackend
from karyo_profiles.storage import ConfigStore, trusted_directory
from composition_files import (CompositionError, InitialDataConflict, check_root_file, encoded, filesystem_key,
                               install_file, private_read, publish, relative, run_handler)

PLAN = Path('/etc/karyo-linux/composition')
STATE = Path('/var/lib/karyo-linux/composition')
NAME = re.compile(r'[a-z][a-z0-9_-]{0,30}')
PASSWORD_LIMIT = 1024


class InterruptedWork(CompositionError):
    """Retained incomplete work that needs an administrator, not another attempt."""


def identifier(value):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ValueError('Invalid composition identifier')
    return value


def read_plan(directory):
    from karyo_profiles.journal import unique_object
    value = json.loads(private_read(directory / 'plan.json'), object_pairs_hook=unique_object)
    if (not isinstance(value, dict) or not {'schema', 'users', 'files', 'extensions'} <= set(value)
            or set(value) - {'schema', 'users', 'files', 'extensions', 'application_visibility'}
            or type(value['schema']) is not int or value['schema'] not in (1, 2)):
        raise ValueError('Unsupported installed composition plan')
    if not isinstance(value['users'], list) or not 1 <= len(value['users']) <= 16:
        raise ValueError('Invalid composition user list')
    protected = False
    scopes, users, accounts, installer = set(), set(), set(), 0
    for user in value['users']:
        if set(user) != {'id', 'label', 'account', 'workspaces'}:
            raise ValueError('Invalid composition user')
        identifier(user['id'])
        if user['id'] in users:
            raise ValueError('Duplicate composition user')
        users.add(user['id'])
        account = user['account']
        if account == {'installer': True}:
            installer += 1
        elif set(account) != {'name', 'administrator'} or type(account['administrator']) is not bool:
            raise ValueError('Invalid composition account')
        else:
            identifier(account['name'])
            if account['name'] in accounts:
                raise ValueError('Duplicate composition account')
            accounts.add(account['name'])
        if not isinstance(user['workspaces'], list) or not 1 <= len(user['workspaces']) <= 32:
            raise ValueError('Invalid composition workspace list')
        for index, workspace in enumerate(user['workspaces']):
            required = {'id', 'title', 'password', 'home_encryption', 'on_leave', 'workstation',
                        'applications', 'desktops', 'application_role'} | ({'account'} if index else set())
            if 'vpn_chain' in workspace:
                if not index or value['schema'] != 2:
                    raise ValueError('Protected networks require a version 2 child workspace')
                try:
                    from karyo_profiles.chain_provision import ChainSeed
                    from karyo_profiles.vpn_chain import ChainPolicy
                except ImportError:
                    raise ValueError('Install a desktop owner with protected provisioning support') from None
                ChainPolicy.parse(workspace['vpn_chain'])
                protected = True
                required.add('vpn_chain')
            if set(workspace) - {'catalog'} != required:
                raise ValueError('Invalid composition workspace')
            if workspace.get('catalog','inherit') not in ('inherit','selected'):
                raise ValueError('Invalid workspace application catalog')
            identifier(workspace['id'])
            key = (user['id'], workspace['id'])
            if key in scopes:
                raise ValueError('Duplicate composition workspace')
            scopes.add(key)
            if index:
                identifier(workspace['account'])
                if workspace['account'] in accounts:
                    raise ValueError('Duplicate composition account')
                accounts.add(workspace['account'])
            if (workspace['password'] not in ('none', 'home', 'separate')
                    or workspace['home_encryption'] not in ('none', 'fscrypt')
                    or workspace['on_leave'] not in ('keep', 'close')
                    or type(workspace['workstation']) is not bool
                    or workspace['home_encryption'] == 'fscrypt' and workspace['password'] != 'separate'
                    or not index and (workspace['password'], workspace['home_encryption'], workspace['on_leave'], workspace['workstation'])
                    != ('none', 'none', 'keep', False)):
                raise ValueError('Invalid composition protection policy')
            DesktopSettings(application_role=workspace['application_role'])
            desktops = workspace['desktops']
            if not isinstance(desktops, list) or not 1 <= len(desktops) <= 32 or len(set(desktops)) != len(desktops):
                raise ValueError('Invalid composition desktop list')
            from karyo_profiles.model import label
            label(workspace['title'])
            for item in desktops:
                label(item)
    if protected != (value['schema'] == 2):
        raise ValueError('Composition version does not match the workspace policy')
    if installer != 1:
        raise ValueError('Composition requires one installer account')
    if len(scopes) > 32:
        raise ValueError('Composition supports at most 32 workspace menu roles')
    targets = set()
    if not isinstance(value['files'], list) or len(value['files']) > 512:
        raise ValueError('Invalid composition file list')
    for entry in value['files']:
        if (set(entry) - {'external'} != {'user', 'workspace', 'target', 'payload'}
                or ('external' in entry and entry['external'] is not True)
                or (entry['user'], entry['workspace']) not in scopes):
            raise ValueError('Invalid composition file binding')
        relative(entry['target'])
        if not isinstance(entry['payload'], str) or not re.fullmatch(r'file-[0-9]{1,3}', entry['payload']):
            raise ValueError('Invalid composition payload')
        key = (entry['user'], entry['workspace'], entry['target'])
        target = key[2]
        existing = [path for user, workspace, path in targets if (user, workspace) == key[:2]]
        for other in ['.config/karyo/desktops.json', *existing]:
            if target == other or target.startswith(other + '/') or other.startswith(target + '/'):
                raise ValueError('Conflicting composition file tree')
        targets.add(key)
    if not isinstance(value['extensions'], list) or len(value['extensions']) > 128:
        raise ValueError('Invalid composition extensions')
    for entry in value['extensions']:
        if (set(entry) != {'user', 'workspace', 'package', 'handler', 'input'}
                or (entry['user'], entry['workspace'], entry['input']) not in targets):
            raise ValueError('Extension requires an explicit workspace input')
    return value


def check_password(password):
    """Reject input the account tools cannot accept before any state is published."""
    if not isinstance(password, str) or not password:
        raise CompositionError('The password must not be empty')
    if any(char in password for char in '\0\r\n'):
        raise CompositionError('The password must be a single line without NUL')
    try:
        size = len(password.encode())
    except UnicodeEncodeError:
        raise CompositionError('The password must be valid UTF-8 text') from None
    if size > PASSWORD_LIMIT:
        raise CompositionError('The password must not exceed 1024 UTF-8 bytes')


def identity(account, *, legacy=False):
    info = Path(account.home).lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise CompositionError('Captured composition home is not a directory')
    if info.st_uid != account.uid or info.st_gid != account.gid:
        raise CompositionError('Captured composition home owner changed')
    if not info.st_mode & stat.S_IXUSR:
        raise CompositionError('Captured composition home is inaccessible to its account')
    if info.st_mode & 0o077:
        raise CompositionError('Captured composition home mode allows group or other access')
    return {'name': account.name, 'uid': account.uid, 'gid': account.gid, 'home': account.home,
            'device': filesystem_key(info.st_dev, legacy=legacy), 'inode': info.st_ino}


class PreparedUserBackend(LocalBackend):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def activate_user(self, pending, password):
        self.callback(pending.account)
        super().activate_user(pending, password)


class Composition:
    def __init__(self, directory, state, owner, *, store=None, accounts=None, handler=run_handler, seed_directory=None):
        self.directory, self.state, self.owner = Path(directory), Path(state), owner
        self.plan = read_plan(self.directory)
        self.store = store if store is not None else ConfigStore()
        self.accounts = accounts if accounts is not None else LocalAccounts()
        self.handler = handler
        self.digest = hashlib.sha256(encoded(self.plan)).hexdigest()
        self.seeds = None
        self.external = {(entry['user'], entry['workspace']) for entry in self.plan['files']
                         if entry.get('external')}
        self.chains = {(user['id'], workspace['id']): workspace for user in self.plan['users']
                       for workspace in user['workspaces'] if 'vpn_chain' in workspace}
        self.external.update(self.chains)
        self.launch = {}
        if seed_directory is not None:
            self.seeds = Path(seed_directory)
            self.check_export()
        descriptor = trusted_directory(self.state, create=True)
        os.fchmod(descriptor, 0o700)
        os.close(descriptor)

    def check_export(self):
        names = [entry['payload'] for entry in self.plan['files'] if entry.get('external')]
        launches = {key: 'chain-' + '.'.join(key) + '.json' for key in self.chains}
        names.extend(launches.values())
        if not names or not self.seeds.is_absolute() or len(set(names)) != len(names):
            raise ValueError('Expected an explicit external file collection')
        fd = trusted_directory(self.seeds)
        try:
            if stat.S_IMODE(os.fstat(fd).st_mode) != 0o700:
                raise CompositionError('External file directory mode must be 0700')
            for name in names:
                check_root_file(os.stat(name, dir_fd=fd, follow_symlinks=False), 'External file', 1024 * 1024)
        finally:
            os.close(fd)
        expected = {'schema': 1, 'plan': self.digest, 'files': names}
        from karyo_profiles.journal import unique_object
        if json.loads(private_read(self.seeds / 'binding.json'), object_pairs_hook=unique_object) != expected:
            raise ValueError('External files do not match this installation plan')
        if launches:
            from karyo_profiles.chain_provision import ChainSeed
            from karyo_profiles.vpn_chain import ChainPolicy
            reserved = set()
            for key, name in launches.items():
                workspace = self.chains[key]
                seed = ChainSeed.parse(private_read(self.seeds / name, limit=65536))
                links = set(vars(seed.links).values())
                if reserved & links:
                    raise ValueError('Repeating a reserved network across workspaces')
                reserved.update(links)
                seed.check_packages(ChainPolicy.parse(workspace['vpn_chain']), workspace['workstation'])
                self.launch[key] = seed

    def needs_export(self, user, workspace):
        return self.seeds is None and (user['id'], workspace['id']) in self.external

    def main_needs_export(self, user, previous):
        """A primary home past seeding no longer needs its external files."""
        return (self.needs_export(user, user['workspaces'][0])
                and (not previous or previous.get('phase') == 'seeding'))

    def prepare_home(self, user, workspace, account):
        key = user['id'], workspace['id']
        # A fresh protected home reaches this callback while its fscrypt key is
        # open. Do not write through the encrypted directory after add() returns.
        for item in self.plan['files']:
            if (item['user'], item['workspace']) == key:
                source = self.directory / 'payload'
                if item.get('external'):
                    if self.seeds is None:
                        raise ValueError('Supply external files before provisioning this workspace')
                    source = self.seeds
                install_file(account, item['target'], private_read(source / item['payload']))
        install_file(account, '.config/karyo/desktops.json', encoded(workspace['desktops']))
        for item in self.plan['extensions']:
            if (item['user'], item['workspace']) == key:
                self.handler(item, account)

    def path(self, user, workspace):
        return self.state / (user['id'] + '.' + workspace['id'] + '.json')

    def receipt(self, user, workspace):
        path = self.path(user, workspace)
        if not path.exists():
            return None
        value = json.loads(private_read(path))
        if value.get('schema') != 1 or value.get('plan') != self.digest:
            raise CompositionError('Existing composition needs an explicit administrator migration')
        return value

    def needs_password(self, user, workspace):
        """Only the creation of a protected account consumes a password."""
        if self.receipt(user, workspace) is not None or self.needs_export(user, workspace):
            return False
        main = user['workspaces'][0]
        independent = user['account'] != {'installer': True}
        if workspace is main:
            return independent
        previous = self.receipt(user, main)
        if (independent and previous is None) or self.main_needs_export(user, previous):
            return False
        return workspace['password'] == 'separate'

    def verify_receipt(self, receipt, owner=None):
        captured = receipt['account']
        account = self.accounts.account(captured['name'])
        # Compare the account first: a changed UID also makes the home owner differ.
        if any(getattr(account, key) != captured.get(key) for key in ('name', 'uid', 'gid', 'home')):
            raise CompositionError('Captured composition account identity changed')
        if identity(account, legacy=type(captured.get('device')) is int) != captured:
            raise CompositionError('Captured composition home identity changed')
        with self.store.locked():
            mapping = self.store.ownership()
            if owner is None:
                if mapping.owner(account.name) != account.name:
                    raise CompositionError('Independent person became a child workspace')
            elif mapping.owner(account.name) != owner.name or receipt.get('owner_uid') != owner.uid:
                raise CompositionError('Captured workspace family changed')
        return account

    def finish(self, user, workspace, account, receipt):
        with self.store.locked():
            before = self.store.settings(account.name)
            expected = DesktopSettings(password=workspace['password'],
                home_encryption=workspace['home_encryption'], on_leave=workspace['on_leave'],
                application_role=workspace['application_role'], workstation=workspace['workstation'])
            if 'vpn_chain' in workspace:
                from karyo_profiles.chain_provision import verify_installed
                from karyo_profiles.vpn_chain import ChainPolicy
                policy = ChainPolicy.parse(workspace['vpn_chain'])
                expected = replace(expected, vpn='chain', vpn_chain=policy, next_outer_loss=policy.outer_loss)
                verify_installed(self.store, account, expected, self.launch.get((user['id'], workspace['id'])))
            allowed = (expected, replace(expected, workstation=False))
            if workspace is user['workspaces'][0]:
                allowed += (DesktopSettings(),)
            if before not in allowed:
                raise InterruptedWork('Workspace settings changed during initial composition')
            self.store.save_settings(account.name, expected)
            self.store.save_workspace_name(account.name, workspace['title'])
        receipt.update(phase='complete', account=identity(account))
        publish(self.path(user, workspace), receipt)
        return account

    def main_account(self, user, *, password=None):
        workspace = user['workspaces'][0]
        previous = self.receipt(user, workspace)
        if self.main_needs_export(user, previous):
            return None
        if previous and previous.get('phase') == 'seeding' and user['account'] == {'installer': True}:
            # Only the installer owner existed before this operation. Recheck
            # identity and replay exact files, never a package handler.
            account = self.verify_receipt(previous)
            if account != self.owner:
                raise CompositionError('Installer owner identity changed')
            if any((item['user'], item['workspace']) == (user['id'], workspace['id'])
                   for item in self.plan['extensions']):
                raise InterruptedWork('Interrupted owner setup needs administrator review')
            try:
                self.prepare_home(user, workspace, account)
            except InitialDataConflict as error:
                # The same conflict stops every replay until it is reviewed.
                raise InterruptedWork(str(error)) from error
            previous['phase'] = 'created'
            publish(self.path(user, workspace), previous)
        if previous:
            if previous.get('phase') == 'pending':
                raise InterruptedWork('Interrupted user creation needs administrator review')
            if previous.get('phase') not in ('created', 'complete'):
                raise CompositionError('Invalid user creation phase')
            account = self.verify_receipt(previous)
            if user['account'] == {'installer': True} and account != self.owner:
                raise CompositionError('Installer owner identity changed')
            return account if previous['phase'] == 'complete' else self.finish(user, workspace, account, previous)
        intent = {'schema': 1, 'plan': self.digest, 'phase': 'pending'}
        if user['account'] == {'installer': True}:
            account = self.owner
            with self.store.locked():
                if self.store.ownership().family(account.name) != (account.name,):
                    raise ValueError('Existing owner family requires explicit migration')
            descriptor = os.open(account.home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                info = os.fstat(descriptor)
                if info.st_uid != account.uid or info.st_gid != account.gid:
                    raise CompositionError('Initial owner home owner changed')
                if info.st_mode & 0o022:
                    raise CompositionError('Initial owner home mode allows group or other writes')
                os.fchmod(descriptor, 0o700)
            finally:
                os.close(descriptor)
            intent.update(phase='seeding', account=identity(account))
            publish(self.path(user, workspace), intent)
            self.prepare_home(user, workspace, account)
        else:
            if password is None:
                return None
            check_password(password)
            publish(self.path(user, workspace), intent)
            try:
                account = UserProvisioner(self.store, PreparedUserBackend(
                    lambda account: self.prepare_home(user, workspace, account))).add(
                    self.owner.uid, user['label'], name=user['account']['name'], password=password,
                    administrator=user['account']['administrator'])
            except CreationError as error:
                if not error.retained:
                    self.path(user, workspace).unlink()
                raise
        intent.update(phase='created', account=identity(account))
        publish(self.path(user, workspace), intent)
        return self.finish(user, workspace, account, intent)

    def child(self, user, workspace, owner, *, password=None):
        previous = self.receipt(user, workspace)
        if previous:
            if previous.get('phase') == 'pending':
                raise InterruptedWork('Interrupted workspace creation needs administrator review')
            if previous.get('phase') not in ('created', 'complete'):
                raise CompositionError('Invalid workspace creation phase')
            account = self.verify_receipt(previous, owner)
            if 'vpn_chain' in workspace and previous['phase'] == 'complete':
                from karyo_profiles.chain_provision import verify_installed
                from karyo_profiles.vpn_chain import ChainPolicy
                policy = ChainPolicy.parse(workspace['vpn_chain'])
                with self.store.locked():
                    current = self.store.settings(account.name)
                    # Preserve a later authenticated loss choice across initialization.
                    if (not current.vpn_chain or current.workstation != workspace['workstation']
                            or replace(current.vpn_chain, outer_loss=policy.outer_loss) != policy):
                        raise ValueError('Installed workspace network changed')
                    verify_installed(self.store, account, current, self.launch.get((user['id'], workspace['id'])))
            return account if previous['phase'] == 'complete' else self.finish(user, workspace, account, previous)
        if self.needs_export(user, workspace):
            return None
        if workspace['password'] == 'separate':
            if password is None:
                return None
            check_password(password)
        else:
            password = None
        if workspace['home_encryption'] == 'fscrypt':
            from composition_system import prepare_storage
            prepare_storage()
        network = {}
        if 'vpn_chain' in workspace:
            from karyo_profiles.vpn_chain import ChainPolicy
            network = dict(vpn_chain=ChainPolicy.parse(workspace['vpn_chain']),
                           chain_seed=self.launch[(user['id'], workspace['id'])],
                           workstation=workspace['workstation'])
        intent = {'schema': 1, 'plan': self.digest, 'phase': 'pending', 'owner_uid': owner.uid}
        publish(self.path(user, workspace), intent)
        try:
            account = AccountProvisioner(self.store, prepare_home=lambda account:
                self.prepare_home(user, workspace, account)).add(owner.uid, workspace['title'],
                name=workspace['account'], protection=workspace['password'], password=password,
                home_encryption=workspace['home_encryption'], on_leave=workspace['on_leave'],
                application_role=workspace['application_role'], **network)
        except CreationError as error:
            if not error.retained:
                self.path(user, workspace).unlink()
            raise
        intent.update(phase='created', account=identity(account))
        publish(self.path(user, workspace), intent)
        return self.finish(user, workspace, account, intent)

    def initialize(self, interrupted=None):
        """Stop at interrupted work, unless the caller supplies a list to collect it."""
        pending = external = 0
        for user in self.plan['users']:
            try:
                owner = self.main_account(user)
            except InterruptedWork:
                if interrupted is None:
                    raise
                # Without a settled owner none of these workspaces may continue.
                interrupted.extend(user['workspaces'])
                continue
            if owner is None:
                if self.needs_export(user, user['workspaces'][0]):
                    external += len(user['workspaces'])
                else:
                    pending += len(user['workspaces'])
                continue
            for workspace in user['workspaces'][1:]:
                try:
                    account = self.child(user, workspace, owner)
                except InterruptedWork:
                    if interrupted is None:
                        raise
                    interrupted.append(workspace)
                    continue
                if account is None:
                    if self.needs_export(user, workspace):
                        external += 1
                    else:
                        pending += 1
        from composition_policy import apply_policy
        apply_policy(self.plan, self.directory, self.state, self.digest)
        return {'status': 'initialized', 'pending_passwords': pending, 'pending_external': external}

    def select(self, user_id, workspace_id):
        user = next((item for item in self.plan['users'] if item['id'] == user_id), None)
        if user is None:
            raise CompositionError('Unknown composition user')
        workspace = next((item for item in user['workspaces'] if item['id'] == workspace_id), None)
        if workspace is None:
            raise CompositionError('Unknown composition workspace')
        return user, workspace

    def configure(self, user_id, workspace_id, password):
        user, workspace = self.select(user_id, workspace_id)
        needed = self.needs_password(user, workspace)
        if needed:
            check_password(password)
        if workspace is user['workspaces'][0]:
            account = self.main_account(user, password=password)
        else:
            owner = self.main_account(user)
            if owner is None:
                if self.needs_export(user, user['workspaces'][0]):
                    raise CompositionError('Supply the external file collection for the primary workspace first')
                raise CompositionError('Configure the independent person before its child workspace')
            account = self.child(user, workspace, owner, password=password)
        if account is None:
            raise CompositionError('Supply the external file collection for this workspace')
        # The selection is settled. Report interrupted work elsewhere instead of
        # letting it withhold the menu policy and this result.
        interrupted = []
        self.initialize(interrupted)
        result = {'status': 'configured', 'uid': account.uid, 'password_set': needed}
        if interrupted:
            result['pending_review'] = len(interrupted)
        return result


def kernel_arguments():
    """Group double-quoted arguments and preserve literal apostrophes and backslashes."""
    # Older supported session packages lack this helper in owner_policy.
    words = re.findall(r'(?:[^" \t\r\n]|"[^"]*"?)+', Path('/proc/cmdline').read_text())
    # Remove quotes around a complete argument or value, never inside a name.
    return [re.sub(r'(^|=)"([^"]*)"$', r'\1\2', word) for word in words]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('operation', choices=('initialize', 'configure', 'apply-system'))
    parser.add_argument('--user')
    parser.add_argument('--workspace')
    parser.add_argument('--seed-directory', type=Path)
    parser.add_argument('--password-stdin', action='store_true')
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.exit(1, 'Run installed composition setup through sudo\n')
    if not (PLAN / 'plan.json').exists():
        if args.operation == 'initialize':
            return 0
        parser.exit(1, 'No installed composition plan\n')
    try:
        if args.operation == 'apply-system':
            if args.user or args.workspace or args.password_stdin or args.seed_directory:
                raise ValueError('System policy has no account arguments')
            from composition_system import image_policy
            image_policy(read_plan(PLAN), PLAN)
            return 0
        if 'boot=live' in kernel_arguments():
            # Ignore a legacy service drop-in but never provision the live user.
            if args.operation == 'initialize':
                return 0
            raise ValueError('Workspace setup requires the installed system')
        from owner_policy import account, read_owner
        selected = account(read_owner())
        owner = LocalAccounts().by_uid(selected.pw_uid)
        with open('/run/lock/karyo-composition.lock', 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            engine = Composition(PLAN, STATE, owner, seed_directory=args.seed_directory)
            if args.operation == 'configure':
                if args.user is None or args.workspace is None:
                    raise CompositionError('Select the declared user and workspace')
                password = None
                needed = engine.needs_password(*engine.select(args.user, args.workspace))
                if needed and args.password_stdin:
                    from karyo_profiles.entrypoints import read_password
                    password = read_password()
                elif needed:
                    password = getpass.getpass('New password (also unlocks encrypted files): ')
                    if password != getpass.getpass('Repeat new password: '):
                        raise CompositionError('The passwords do not match')
                result = engine.configure(args.user, args.workspace, password)
                password = None
                if not result['password_set']:
                    print('No password was needed. Existing passwords were not changed.', file=sys.stderr)
                if result.get('pending_review'):
                    print('Other interrupted workspaces still need administrator review.', file=sys.stderr)
            else:
                if args.user or args.workspace or args.password_stdin:
                    raise ValueError('Initialize has no password arguments')
                result = engine.initialize()
            print(json.dumps(result))
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError) as error:
        # Library messages may quote input; only fixed composition diagnostics are shown.
        if isinstance(error, CompositionError):
            print('Composition setup stopped: ' + str(error), file=sys.stderr)
            return 1
        print('Composition setup needs administrator review; existing data was retained. No password was logged.', file=sys.stderr)
        return 1
