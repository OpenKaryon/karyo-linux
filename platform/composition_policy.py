# SPDX-License-Identifier: GPL-3.0-or-later
"""Translate installed application IDs into the declared workspace menu policy."""
import json
import os
from pathlib import Path
import re
import subprocess

from karyo_profiles.application_catalog import load, parse
from karyo_profiles.storage import atomic_write, trusted_directory
from composition_files import encoded, private_read, publish
from composition_system import masked_units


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
        inherited = set(roles['home'] + roles['work']) - selected_roles
        for section, entries in (installed_ids or system_ids()).items():
            for name in entries:
                result[section][name] = sorted(set(result[section].get(name, inherited)) - selected_roles)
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


def apply_policy(plan, directory, state, digest, *, policy_path=Path('/etc/karyo/application-roles.json'),
                 files_for_package=package_files, mask=True):
    receipt = state / 'policy.json'
    if receipt.exists():
        previous = json.loads(private_read(receipt))
        if previous.get('plan') != digest or previous.get('phase') != 'complete':
            raise ValueError('Interrupted composition policy needs administrator review')
        return
    current = load(policy_path)
    generated = application_policy(plan, current, files_for_package)
    units = masked_units(directory)
    publish(receipt, {'schema': 1, 'plan': digest, 'phase': 'pending', 'previous': current})
    descriptor = trusted_directory(policy_path.parent, create=True)
    try:
        atomic_write(descriptor, policy_path.name, encoded(generated), mode=0o644)
    finally:
        os.close(descriptor)
    if units and mask:
        subprocess.run(['/usr/bin/systemctl', 'mask', '--', *units], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30)
    publish(receipt, {'schema': 1, 'plan': digest, 'phase': 'complete'})
