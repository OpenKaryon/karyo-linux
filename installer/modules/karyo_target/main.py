# SPDX-License-Identifier: GPL-3.0-or-later
"""Configure only the unpacked installation target after its user exists."""
import os
from pathlib import Path
import re
import stat

LIVE_FILES = (
    'etc/systemd/system/lightdm.service.d/20-karyo-live.conf',
    'etc/systemd/system/graphical.target.wants/karyo-live-prepare.service',
    'etc/systemd/system/karyo-live-prepare.service',
    'etc/lightdm/lightdm.conf.d/50-karyo-live.conf',
    'usr/libexec/karyo-live-prepare',
)


def configured_account(root, username):
    if not isinstance(username, str) or re.fullmatch(r'[a-z_][a-z0-9_-]{0,30}', username) is None:
        raise ValueError('The installer did not provide an ordinary account name')
    passwd = root / 'etc/passwd'
    if passwd.is_symlink() or not passwd.is_file():
        raise ValueError('The unpacked target account database is unavailable')
    ordinary = []
    for line in passwd.read_text().splitlines():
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


def configure_target(root, username, call):
    root = Path(root).resolve(strict=True)
    if root == Path('/') or not root.is_dir():raise ValueError('Use the mounted installation target')
    configured_account(root, username)
    # The squashfs source has no live account. Never delete arbitrary users or
    # homes to make a target look clean. Unexpected accounts stop installation.
    for relative in LIVE_FILES:
        path = target_path(root, relative)
        try:info = path.lstat()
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
