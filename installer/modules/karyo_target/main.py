# SPDX-License-Identifier: GPL-3.0-or-later
"""Configure only the unpacked installation target after its user exists."""
import os
from pathlib import Path
import re
import stat
import shlex
import tempfile

LIVE_FILES = (
    'etc/systemd/system/lightdm.service.d/20-karyo-live.conf',
    'etc/systemd/system/graphical.target.wants/karyo-live-prepare.service',
    'etc/systemd/system/karyo-live-prepare.service',
    'etc/lightdm/lightdm.conf.d/50-karyo-live.conf',
    'usr/libexec/karyo-live-prepare',
)
# Drop-in directories that a target without live-only files need not contain.
OPTIONAL_LIVE_DIRECTORIES = (
    'etc/systemd/system/lightdm.service.d',
    'etc/lightdm/lightdm.conf.d',
)


def configured_account(root, username):
    if not isinstance(username, str) or re.fullmatch(r'[a-z_][a-z0-9_-]{0,30}', username) is None:
        raise ValueError('The installer did not provide an ordinary account name')
    passwd = root / 'etc/passwd'
    if passwd.is_symlink() or not passwd.is_file():
        raise ValueError('The unpacked target account database is unavailable')
    ordinary = []
    for line in passwd.read_text(encoding='utf-8').splitlines():
        fields = line.split(':')
        if len(fields) != 7:raise ValueError('Invalid target account database')
        uid = int(fields[2])
        if 1000 <= uid < 65534:ordinary.append((fields[0], uid))
    if len(ordinary) != 1 or ordinary[0][0] != username or ordinary[0][1] >= 17384:
        raise ValueError('The target must contain only its selected initial ordinary account')


def target_path(root, relative):
    parts = Path(relative).parts
    for depth in range(1, len(parts)):
        parent = root.joinpath(*parts[:depth])
        if parent.is_symlink() or not parent.is_dir():
            raise ValueError('Unexpected target directory: ' + str(Path(*parts[:depth])))
    return root / relative



def keyboard_defaults(text):
    """Extend native installer choices without executing shell configuration."""
    keys = ('XKBLAYOUT', 'XKBVARIANT', 'XKBOPTIONS')
    values = {}
    lines = text.splitlines()
    for line in lines:
        match = re.match(r'^\s*(?:export\s+)?(XKBLAYOUT|XKBVARIANT|XKBOPTIONS)\s*=(.*)$', line)
        if match:
            words = shlex.split(match[2], comments=True, posix=True)
            if len(words) > 1:
                raise ValueError('Invalid target keyboard assignment')
            value = words[0] if words else ''
            if not re.fullmatch(r'[A-Za-z0-9_+,:-]*', value):
                raise ValueError('Unsupported target keyboard value')
            values[match[1]] = value
    # Empty means unset here, as it already does for variants and options.
    layouts = (values.get('XKBLAYOUT') or 'us').split(',')
    if not all(layouts) or len(layouts) > 4:
        raise ValueError('The target keyboard must have one to four layouts')
    variants = values.get('XKBVARIANT', '').split(',')
    if len(variants) > len(layouts):
        raise ValueError('Target keyboard variants do not match its layouts')
    variants += [''] * (len(layouts) - len(variants))
    for layout in ('us', 'ru'):
        if layout not in layouts and len(layouts) < 4:
            layouts.append(layout);variants.append('')
    options = [v for v in values.get('XKBOPTIONS', '').split(',') if v]
    if len(layouts) > 1 and not any(v.startswith('grp:') for v in options):
        options.append('grp:alt_shift_toggle')
    chosen = dict(XKBLAYOUT=','.join(layouts), XKBVARIANT=','.join(variants), XKBOPTIONS=','.join(options))
    # Remove only the three managed assignments; retain comments, model and
    # unrelated native configuration. A repeated application is byte-stable.
    kept = [line for line in lines if not re.match(r'^\s*(?:export\s+)?(?:XKBLAYOUT|XKBVARIANT|XKBOPTIONS)\s*=', line)]
    return '\n'.join(kept + [key + '="' + chosen[key] + '"' for key in keys]) + '\n'


def configure_keyboard(root):
    directory = target_path(root, 'etc/default')
    directory.mkdir(exist_ok=True)
    path = target_path(root, 'etc/default/keyboard')
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError('Unexpected target keyboard configuration object')
    original = path.read_text() if path.exists() else ''
    updated = keyboard_defaults(original)
    if updated == original:
        return
    descriptor, temporary = tempfile.mkstemp(prefix='.karyo-keyboard-', dir=directory)
    try:
        with os.fdopen(descriptor, 'w') as stream:
            stream.write(updated);stream.flush();os.fsync(stream.fileno())
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)


def configure_identity(root):
    """Drop the known live-only identity view in the fresh installation target."""
    vendor = target_path(root, 'usr/lib/os-release')
    if vendor.is_symlink() or not vendor.is_file() or vendor.stat().st_size > 16384:
        raise ValueError('The target vendor identity is unavailable')
    text = vendor.read_text()
    if 'ID=karyo' not in text.splitlines():
        raise ValueError('The target vendor identity is not Karyo')
    path = target_path(root, 'etc/os-release')
    expected = '../usr/lib/os-release'
    if path.is_symlink() and os.readlink(path) == expected:
        return
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
        raise ValueError('Unexpected live identity object in the target')
    original = path.read_text()
    tail = original[len(text):] if original.startswith(text) else ''
    if original != text and re.fullmatch(r'IMAGE_ID=live\nBUILD_ID=[0-9]{8}T[0-9]{6}Z\n', tail) is None:
        raise ValueError('Unexpected live identity contents in the target')
    path.unlink();path.symlink_to(expected)


def configure_target(root, username, call):
    root = Path(root).resolve(strict=True)
    if root == Path('/') or not root.is_dir():raise ValueError('Use the mounted installation target')
    configured_account(root, username)
    configure_identity(root)
    configure_keyboard(root)
    # The squashfs source has no live account. Never delete arbitrary users or
    # homes to make a target look clean. Unexpected accounts stop installation.
    for relative in LIVE_FILES:
        parent = str(Path(relative).parent)
        try:
            # Only true absence is skipped; target_path still rejects links and
            # non-directories in every existing component.
            if parent in OPTIONAL_LIVE_DIRECTORIES:target_path(root, parent).lstat()
            path = target_path(root, relative)
            info = path.lstat()
        except FileNotFoundError:continue
        if not (stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode)):
            raise ValueError('Unexpected live-only target object: ' + relative)
        path.unlink()
    resolver = target_path(root, 'etc/resolv.conf')
    expected = '../run/systemd/resolve/stub-resolv.conf'
    if not (resolver.is_symlink() and os.readlink(resolver) == expected):
        if resolver.is_mount():raise ValueError('The target resolver is still a bind mount')
        if resolver.exists() or resolver.is_symlink():resolver.unlink()
        resolver.symlink_to(expected)
    # displaymanager runs later and applies the user's separate autologin
    # choice. This file selects only the session, never an account/password.
    directory = target_path(root, 'etc/lightdm/lightdm.conf.d')
    directory.mkdir(exist_ok=True)
    (directory / '40-karyo-session.conf').write_text('[Seat:*]\nuser-session=karyo\n')
    for arguments in (
        ['/usr/sbin/karyo-linux-owner', 'set-owner', username],
        ['/usr/sbin/update-initramfs', '-u', '-k', 'all'],
    ):
        status = call(arguments)
        if status != 0:raise RuntimeError('Target command failed: ' + arguments[0])


def pretty_name():
    return 'Preparing the installed Karyo desktop'


def run():
    import libcalamares
    try:
        mount = libcalamares.globalstorage.value('rootMountPoint')
        if not isinstance(mount, str) or not Path(mount).is_absolute() or not Path(mount).is_mount():
            raise ValueError('Calamares has not mounted an installation target')
        configure_target(mount, libcalamares.globalstorage.value('username'),
                         libcalamares.utils.target_env_call)
        return None
    except (OSError, ValueError, RuntimeError) as error:
        return ('Karyo target configuration failed', str(error))
