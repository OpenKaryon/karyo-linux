# SPDX-License-Identifier: GPL-3.0-or-later
"""Initial Workstation desktop policy, delegated to the public DE provisioner."""
from dataclasses import replace
import json
import argparse
import fcntl
import stat
import sys
import os
from pathlib import Path
import re
import tempfile

from karyo_profiles.model import DesktopSettings, root_file
from karyo_profiles.provision import AccountProvisioner, CreationError
from karyo_profiles.storage import ConfigStore
from owner_policy import CONFIG, account, read_owner


def kernel_arguments():
    """Group double-quoted arguments and preserve literal apostrophes and backslashes."""
    # Older supported session packages lack this helper in owner_policy.
    words = re.findall(r'(?:[^" \t\r\n]|"[^"]*"?)+', Path('/proc/cmdline').read_text())
    # Remove quotes around a complete argument or value, never inside a name.
    return [re.sub(r'(^|=)"([^"]*)"$', r'\1\2', word) for word in words]


def owner_account():
    if CONFIG.exists() or CONFIG.is_symlink():
        return account(read_owner())
    tokens = kernel_arguments()
    if 'boot=live' not in tokens:
        raise ValueError('Initial workstation owner has not been configured')
    choices = [value.partition('=')[2] for value in tokens
               if value.startswith(('username=', 'live-config.username='))]
    return account(choices[-1] if choices else 'user')


def publish(path, value):
    descriptor, temporary = tempfile.mkstemp(prefix='.workstation-', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'w') as stream:
            json.dump(value, stream);stream.write('\n');stream.flush();os.fsync(stream.fileno())
        os.replace(temporary, path)
        descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:os.fsync(descriptor)
        finally:os.close(descriptor)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)


def initialize(owner, store, provisioner, state):
    """One fresh family, preserving populated systems and later admin edits."""
    previous = json.loads(root_file(state)) if state.exists() else None
    if previous is not None:
        if not isinstance(previous, dict):
            raise ValueError('Invalid workstation intent')
        if previous.get('schema') != 1 or previous.get('owner_uid') != owner.pw_uid:
            raise ValueError('Existing workstation intent needs administrator migration')
        if previous.get('phase') in ('complete', 'skipped'):
            return 'Existing Workstation intent retained; no accounts or settings replaced'
        if previous.get('phase') != 'created':
            raise ValueError('Interrupted Work provisioning needs administrator review')
        child_name = previous['child']
    else:
        with store.locked():
            family = store.ownership().family(owner.pw_name)
            if family != (owner.pw_name,):
                # Removing these accounts later must not look like a fresh system.
                publish(state, {'schema': 1, 'owner_uid': owner.pw_uid, 'phase': 'skipped'})
                return 'Existing desktop family preserved; initial Work preset not applied'
        previous = {'schema': 1, 'owner_uid': owner.pw_uid, 'phase': 'pending'}
        publish(state, previous)
        try:
            # The DE saves this before activating the account. An interruption
            # cannot leave a usable Work without its preset.
            child = provisioner.add(owner.pw_uid, 'Work', protection='none', workstation=True)
        except CreationError as error:
            if not error.retained:
                state.unlink()
            raise
        child_name = child.name
        previous.update(phase='created', child=child_name, child_uid=child.uid, workstation=True)
        publish(state, previous)
    with store.locked():
        family = store.ownership().family(owner.pw_name)
        if child_name not in family or store.ownership().owner(child_name) != owner.pw_name:
            raise ValueError('Captured Work account is no longer in the initial family')
        captured = provisioner.backend.accounts.account(child_name)
        if captured.uid != previous['child_uid']:
            raise ValueError('Captured Work account identity changed')
        if previous.get('workstation') is not True:
            # Only older receipts predate the preset at activation. For new
            # accounts, preserve any changes made since activation.
            settings = store.settings(child_name)
            if settings == DesktopSettings():
                store.save_settings(child_name, replace(settings, workstation=True))
            elif not settings.workstation:
                raise ValueError('Work settings changed before initial preset completion')
    previous['phase'] = 'complete';publish(state, previous)
    return 'Fresh Home and Work preset initialized through the DE provisioner'


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('operation', choices=('initialize',))
    parser.parse_args()
    if os.geteuid() != 0:
        parser.exit(1, 'Run initial workstation policy as root\n')
    composition = Path('/etc/karyo-linux/composition/plan.json')
    if composition.exists() or composition.is_symlink():
        # A supplied composition owns account selection, including pending or
        # interrupted setup. Never create an additional demonstration child.
        print('Declarative composition selected; demonstration preset skipped')
        return 0
    try:
        directory = Path('/var/lib/karyo-linux')
        directory.mkdir(mode=0o755, parents=True, exist_ok=True)
        metadata = directory.lstat()
        if not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != 0 or metadata.st_mode & 0o022:
            raise ValueError('Workstation intent needs a trusted root directory')
        with open('/run/lock/karyo-workstation.lock', 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            store = ConfigStore()
            print(initialize(owner_account(), store, AccountProvisioner(store),
                             directory / 'workstation.json'))
        return 0
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        print('Workstation initialization did not finish: ' + str(error), file=sys.stderr)
        return 1
