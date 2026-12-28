# SPDX-License-Identifier: GPL-3.0-or-later
"""Translate installed application IDs into the declared workspace menu policy."""
import json
import os
from pathlib import Path
import re
import subprocess

from karyo_profiles.application_catalog import load, parse
from karyo_profiles.journal import unique_object
from karyo_profiles.storage import atomic_write, trusted_directory
from composition_files import CompositionError, encoded, filesystem_key, private_read, publish
from composition_system import masked_units

# Rootless container setup ships with this runtime, not with a declared application.
# The workstation setting selects it; explicit hides and narrower roles still apply.
CONTAINER_SETUP = 'karyo-workstation-containers.desktop'


def application_policy(plan, current, files_for_package, installed_ids=None):
    roles = {'home': [], 'work': []}
    selected, selected_roles = {}, set()
    for user in plan['users']:
        for workspace in user['workspaces']:
            role = workspace['application_role']
            roles['work' if workspace['workstation'] else 'home'].append(role)
            if workspace.get('catalog') == 'selected':
                selected_roles.add(role)
            for package in workspace['applications']:
                name = package.partition('=')[0]
                selected.setdefault(name, set()).add(role)
    result = {'version': 1, 'applications': {}, 'autostart': {}}
    if current:
        for section in ('applications', 'autostart'):
            for name, old_roles in current[section].items():
                result[section][name] = sorted({item for role in old_roles for item in roles.get(role, [role])})
    if selected_roles:
        everyone = set(roles['home'] + roles['work'])
        for section, entries in (installed_ids or system_ids()).items():
            for name in entries:
                hidden = selected_roles
                if (section, name) == ('autostart', CONTAINER_SETUP):
                    hidden = selected_roles.difference(roles['work'])
                result[section][name] = sorted(set(result[section].get(name, everyone)) - hidden)
    selected_ids = {'applications': {}, 'autostart': {}}
    for package, visible in selected.items():
        for filename in files_for_package(package):
            path = Path(filename)
            if path.parent == Path('/usr/share/applications') and path.name.endswith('.desktop'):
                selected_ids['applications'].setdefault(path.name, set()).update(visible)
            if path.parent == Path('/etc/xdg/autostart') and path.name.endswith('.desktop'):
                selected_ids['autostart'].setdefault(path.name, set()).update(visible)
    for section in selected_ids:
        result[section].update({name: sorted(visible) for name, visible in selected_ids[section].items()})
    visibility = plan.get('application_visibility', {})
    if set(visibility) - {'hidden_launchers','hidden_autostart','hidden_packages'}:
        raise ValueError('Invalid composition launcher visibility')
    for package in visibility.get('hidden_packages',[]):
        for filename in files_for_package(package):
            path = Path(filename)
            if path.parent == Path('/usr/share/applications') and path.name.endswith('.desktop'):
                result['applications'][path.name] = []
            if path.parent == Path('/etc/xdg/autostart') and path.name.endswith('.desktop'):
                result['autostart'][path.name] = []
    for field, section in (('hidden_launchers','applications'),('hidden_autostart','autostart')):
        for name in visibility.get(field,[]):
            result[section][name] = []
    return parse(encoded(result))


def system_ids():
    return {section: [path.name for path in directory.glob('*.desktop')]
            for section, directory in (('applications', Path('/usr/share/applications')),
                                       ('autostart', Path('/etc/xdg/autostart')))}


def package_files(package):
    if not isinstance(package, str) or not re.fullmatch(r'[a-z0-9][a-z0-9+.-]+(?::(?:amd64|i386))?', package):
        raise ValueError('Application package name is invalid')
    result = subprocess.run(['/usr/bin/dpkg-query', '-L', package], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=15)
    if result.returncode:
        raise ValueError('A declared application package is not installed')
    return result.stdout.splitlines()


def policy_identity(path, *, legacy=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    return [filesystem_key(info.st_dev, legacy=legacy), info.st_ino, info.st_ctime_ns]


def apply_policy(plan, directory, state, digest, *, policy_path=Path('/etc/karyo/application-roles.json'),
                 files_for_package=package_files, mask=True):
    receipt = state / 'policy.json'
    interrupted = None
    if os.path.lexists(receipt):
        interrupted = json.loads(private_read(receipt), object_pairs_hook=unique_object)
        if not isinstance(interrupted, dict) or interrupted.get('schema') != 1:
            raise CompositionError('Invalid composition policy receipt needs administrator review')
        if interrupted.get('plan') != digest:
            raise CompositionError('Composition policy belongs to another plan and needs administrator review')
        if interrupted.get('phase') == 'complete':
            return
        if interrupted.get('phase') not in ('pending', 'written') or 'previous' not in interrupted:
            raise CompositionError('Interrupted composition policy needs administrator review')
    saved = interrupted and interrupted.get('original')
    legacy = isinstance(saved, list) and len(saved) == 3 and type(saved[0]) is int
    observed = policy_identity(policy_path, legacy=legacy)
    current = load(policy_path)
    previous = current if interrupted is None else interrupted['previous']
    generated = application_policy(plan, previous, files_for_package)
    units = masked_units(directory)
    original = observed if interrupted is None else interrupted.get('original')
    intent = {'schema': 1, 'plan': digest, 'phase': 'pending', 'previous': previous,
              'original': original, 'generated': generated, 'units': units, 'mask': mask}
    if policy_identity(policy_path, legacy=legacy) != observed:
        raise CompositionError('Application policy changed during setup and needs administrator review')
    written = False
    if interrupted is None:
        publish(receipt, intent)
    else:
        # Resume only when every recorded input reproduces the same intent.
        if encoded({**intent, 'phase': interrupted['phase']}) != encoded(interrupted):
            raise CompositionError('Interrupted composition policy inputs cannot be verified; administrator review needed')
        written = encoded(current) == encoded(generated)
        # Previous content after a recorded write is a manual restore, not a missed write.
        if not written and (interrupted['phase'] == 'written' or encoded(current) != encoded(previous)
                            or original is None or original != observed):
            raise CompositionError('Application policy may have been edited after interruption and needs administrator review')
    if not written:
        descriptor = trusted_directory(policy_path.parent, create=True)
        try:
            atomic_write(descriptor, policy_path.name, encoded(generated), mode=0o644)
        finally:
            os.close(descriptor)
    publish(receipt, {**intent, 'phase': 'written'})
    if units and mask:
        subprocess.run(['/usr/bin/systemctl', 'mask', '--', *units], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30)
    publish(receipt, {'schema': 1, 'plan': digest, 'phase': 'complete'})
