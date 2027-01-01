# SPDX-License-Identifier: GPL-3.0-or-later
"""Root-owned composition data and non-replacing home file publication."""
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import uuid

from karyo_profiles.model import root_file
from karyo_profiles.storage import atomic_write, trusted_directory


class CompositionError(ValueError):
    """A fixed diagnostic without input data, safe to show to the administrator."""


class InitialDataConflict(CompositionError):
    """The account already has different data in a file we would seed."""


def encoded(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False) + '\n').encode()


def check_root_file(info, subject, limit):
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise CompositionError(subject + ' must be a regular file with one link')
    if info.st_uid != 0:
        raise CompositionError(subject + ' owner must be root')
    if stat.S_IMODE(info.st_mode) != 0o600:
        raise CompositionError(subject + ' mode must be 0600')
    if info.st_size > limit:
        raise CompositionError(subject + ' exceeds its size limit')


def private_read(path, limit=1024 * 1024):
    path = Path(path)
    directory = trusted_directory(path.parent)
    try:
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    finally:
        os.close(directory)
    with os.fdopen(descriptor, 'rb') as stream:
        check_root_file(os.fstat(stream.fileno()), 'Composition input', limit)
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Composition input exceeds its limit')
    return data


def publish(path, value):
    path = Path(path)
    directory = trusted_directory(path.parent, create=True)
    try:
        atomic_write(directory, path.name, encoded(value), mode=0o600)
    finally:
        os.close(directory)


def relative(value):
    if (not isinstance(value, str) or not value or value.startswith('/') or '\\' in value
            or any(part in ('', '.', '..') for part in value.split('/'))
            or len(value) > 512 or any(ord(char) < 32 for char in value)):
        raise ValueError('Composition destination requires a bounded relative path')
    return value.split('/')


def filesystem_key(device, *, legacy=False):
    """Keep receipts valid across ext4 device renumbering, never by inode alone."""
    if legacy or not os.major(device):
        return device
    node = Path('/dev/block') / f'{os.major(device)}:{os.minor(device)}'
    try:
        info = node.stat()
    except FileNotFoundError:
        # Some environments do not expose block devices. Retain the strict
        # device check for those filesystems, as for pre-UUID receipts.
        return device
    if not stat.S_ISBLK(info.st_mode) or info.st_rdev != device:
        raise CompositionError('Composition storage device changed')
    probe = subprocess.run(['/usr/sbin/blkid', '-p', '-s', 'TYPE', '-s', 'UUID', '-o', 'export', str(node)],
                           capture_output=True, timeout=10)
    if probe.returncode != 0 or node.stat().st_rdev != device:
        raise CompositionError('Cannot identify composition filesystem')
    fields = dict(line.split(b'=', 1) for line in probe.stdout.splitlines() if b'=' in line)
    if fields.get(b'TYPE') != b'ext4':
        return device
    value = fields.get(b'UUID', b'')
    if not re.fullmatch(rb'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}', value):
        raise CompositionError('Missing ext4 identity for composition')
    return 'ext4:' + value.decode('ascii')


def install_file(account, target, data):
    """Publish new files, accepting only an exact initial value on retry."""
    parts = relative(target)
    parent = os.open(account.home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for component in [None, *parts[:-1]]:
            if component is not None:
                try:
                    os.mkdir(component, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
                else:
                    try:
                        os.chown(component, account.uid, account.gid, dir_fd=parent, follow_symlinks=False)
                    except OSError:
                        os.rmdir(component, dir_fd=parent)
                        raise
                child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
                os.close(parent)
                parent = child
            info = os.fstat(parent)
            if info.st_uid not in (0, account.uid):
                raise CompositionError('Composition home directory owner changed')
            if info.st_mode & 0o022:
                raise CompositionError('Composition home directory mode allows group or other writes')
            # A hard stop between mkdir and chown leaves a root-only directory.
            # It cannot be told apart from operator data, so never adopt it.
            search = stat.S_IXUSR
            if info.st_uid != account.uid:
                # Match the handler's --init-groups. A matching group takes
                # precedence even when only other users have search access.
                groups = os.getgrouplist(account.name, account.gid)
                search = stat.S_IXGRP if info.st_gid in groups else stat.S_IXOTH
            if not info.st_mode & search:
                raise CompositionError('Existing home directory is inaccessible to its account')
        try:
            previous = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        except FileNotFoundError:
            pass
        else:
            with os.fdopen(previous, 'rb') as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise CompositionError('Existing home file type conflicts with initial composition')
                if info.st_uid != account.uid or info.st_gid != account.gid:
                    raise CompositionError('Existing home file owner conflicts with initial composition')
                if stat.S_IMODE(info.st_mode) != 0o600:
                    raise CompositionError('Existing home file mode conflicts with initial composition')
                if stream.read(len(data) + 1) != data:
                    raise InitialDataConflict('Existing home data conflicts with initial composition')
            return
        temporary = '.karyo-composition-' + uuid.uuid4().hex
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        try:
            with os.fdopen(descriptor, 'wb') as stream:
                os.fchmod(stream.fileno(), 0o600)
                os.fchown(stream.fileno(), account.uid, account.gid)
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temporary, parts[-1], src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
        finally:
            os.unlink(temporary, dir_fd=parent)
        os.fsync(parent)
    finally:
        os.close(parent)


def package_owner(path, package):
    result = subprocess.run(['/usr/bin/dpkg-query', '-S', str(path)], text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
    expected = package.partition('=')[0].removesuffix(':amd64')
    matches = [line.rsplit(': ', 1) for line in result.stdout.splitlines()]
    if (result.returncode or len(matches) != 1 or len(matches[0]) != 2 or matches[0][1] != str(path)
            or matches[0][0].removesuffix(':amd64') != expected):
        raise ValueError('Composition handler must belong to its installed package')


def run_handler(entry, account, directory=Path('/usr/share/karyo-linux/composition-handlers')):
    identifier = entry['handler']
    if not isinstance(identifier, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*){2,5}', identifier):
        raise ValueError('Composition handler identifier is invalid')
    path = directory / (identifier + '.json')
    parent = trusted_directory(path.parent)
    try:
        value = json.loads(root_file(path.name, dir_fd=parent))
    finally:
        os.close(parent)
    package_owner(path, entry['package'])
    if (not isinstance(value, dict) or set(value) != {'schema', 'id', 'package', 'executable', 'arguments', 'network'}
            or value['schema'] != 1 or value['id'] != identifier or value['network'] != 'none'
            or value['package'] != entry['package'].partition('=')[0].removesuffix(':amd64')):
        raise ValueError('Unsupported installed composition handler')
    executable = Path(value['executable'])
    if not str(executable).startswith(('/usr/bin/', '/usr/libexec/')) or '..' in executable.parts:
        raise ValueError('Handler requires an installed executable')
    parent = trusted_directory(executable.parent)
    os.close(parent)
    info = executable.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != 0:
        raise CompositionError('Handler executable must be a regular file owned by root')
    if info.st_mode & 0o6022 or not info.st_mode & 0o111:
        raise CompositionError('Handler executable mode is unsafe or not executable')
    package_owner(executable, entry['package'])
    arguments = value['arguments']
    if (not isinstance(arguments, list) or not 1 <= len(arguments) <= 16
            or any(not isinstance(item, str) or len(item) > 1024 or any(c in item for c in '\0\r\n') for item in arguments)
            or sum(item.count('{input}') for item in arguments) != 1):
        raise ValueError('Handler arguments require one explicit input placeholder')
    relative(entry['input'])
    input_path = str(Path(account.home) / entry['input'])
    argv = [item.replace('{input}', input_path) for item in arguments]
    # Offline imports run as the destination UID in a fresh empty network stack,
    # without a GUI/bus environment or any root capability. A VPN is never started
    # while preparing a workspace; normal application launch belongs to the DE.
    result = subprocess.run(['/usr/bin/unshare', '--net', '--', '/usr/bin/setpriv',
        '--bounding-set=-all', '--inh-caps=-all', '--ambient-caps=-all', '--no-new-privs',
        '--reuid=' + str(account.uid), '--regid=' + str(account.gid), '--init-groups',
        str(executable), *argv], cwd=account.home,
        env={'HOME': account.home, 'USER': account.name, 'LOGNAME': account.name,
             'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LANG': 'C.UTF-8',
             'XDG_CONFIG_HOME': account.home + '/.config', 'XDG_DATA_HOME': account.home + '/.local/share'},
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if result.returncode:
        raise ValueError('Offline composition handler did not complete')
