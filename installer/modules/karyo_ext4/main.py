# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare only fresh ext4 filesystems selected for encrypted workspaces."""
from pathlib import Path
import os
import re
import stat
import subprocess
import sys
import uuid

DETAIL_LIMIT = 500


def pretty_name():
    return 'Preparing encrypted workspace storage'


def required():
    directory = Path('/etc/karyo-linux/composition')
    if not os.path.lexists(directory/'plan.json'):
        return False
    sys.path[:0] = ['/usr/lib/karyo-linux', '/usr/libexec/karyo/profiles']
    try:
        from composition_runtime import read_plan
        plan = read_plan(directory)
    finally:
        del sys.path[:2]
    return any(item['home_encryption'] == 'fscrypt'
               for user in plan['users'] for item in user['workspaces'])


def targets(choices, rows):
    if not isinstance(choices, dict) or choices.get('install') != 'erase' or not isinstance(rows, list):
        raise ValueError('Encrypted workspaces require a dedicated disk')
    selected = {}
    for row in rows:
        mount = row.get('mountPoint')
        if mount not in ('/', '/home'):
            continue
        path = row.get('device')
        if (mount in selected or row.get('claimed') is not True or row.get('fs') != 'ext4'
                or not isinstance(path, str) or not re.fullmatch('/dev/[a-zA-Z0-9._-]+', path)
                or not isinstance(row.get('uuid'), str)):
            raise ValueError('Refusing to modify existing or unconfirmed home storage')
        selected[mount] = (path, str(uuid.UUID(row['uuid'])))
    if '/' not in selected or len({p for p, _ in selected.values()}) != len(selected):
        raise ValueError('Missing or ambiguous target root partition')
    return list(selected.values())


def command(*args):
    try:
        return subprocess.check_output(args, text=True, errors='replace', timeout=60,
                                       env={'LC_ALL':'C'}, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as error:
        # tune2fs explains some failures on stdout. Keep the tail of both
        # streams, with stderr last so that it survives truncation.
        detail = ' '.join(f'{error.stdout or ""} {error.stderr or ""}'.split())
        if len(detail) > DETAIL_LIMIT:
            detail = '...' + detail[-DETAIL_LIMIT:]
        raise RuntimeError(f'{args[0]} failed on {args[-1]} with exit status {error.returncode}'
                           + (': ' + detail if detail else '')) from error


def inspect(path, expected):
    info = os.lstat(path)
    if not stat.S_ISBLK(info.st_mode):
        raise ValueError('The selected partition is no longer a block device')
    identity = f'{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}'
    if any(row.split()[2] == identity for row in Path('/proc/self/mountinfo').read_text().splitlines()):
        raise ValueError('Cannot change a mounted filesystem')
    attrs = dict(line.split('=', 1) for line in command('/usr/sbin/blkid', '-p', '-o', 'export', path).splitlines())
    if attrs.get('TYPE') != 'ext4' or attrs.get('UUID') != expected:
        raise ValueError('The formatted filesystem identity changed')
    features = [line.partition(':')[2].split() for line in command('/usr/sbin/tune2fs', '-l', path).splitlines()
                if line.startswith('Filesystem features:')]
    if len(features) != 1:
        raise ValueError('Cannot determine ext4 features')
    return 'encrypt' in features[0]


def prepare(devices):
    for path, filesystem in devices:
        inspect(path, filesystem)
    for path, filesystem in devices:
        if not inspect(path, filesystem):
            command('/usr/sbin/tune2fs', '-O', 'encrypt', path)
            if not inspect(path, filesystem):
                raise ValueError('The new filesystem lacks encryption support')


def run():
    import libcalamares
    try:
        if required():
            storage = libcalamares.globalstorage
            prepare(targets(storage.value('partitionChoices'), storage.value('partitions')))
        return None
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, ImportError, subprocess.SubprocessError) as error:
        return ('Cannot enable encrypted workspaces on this disk', str(error))
