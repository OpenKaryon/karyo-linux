# SPDX-License-Identifier: GPL-3.0-or-later
"""Initial distribution-owner intent, applied before the first graphical login."""
import argparse
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import sys
import tempfile

CONFIG = Path('/etc/karyo-linux/owner.json')


def account(value, lookup=pwd.getpwnam):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z_][a-z0-9_-]{0,30}', value):
        raise ValueError('Choose an ordinary local account name')
    selected = lookup(value)
    if not 1000 <= selected.pw_uid < 17384:
        raise ValueError('The owner must fit the DE account range')
    return selected


def read_owner(path=CONFIG):
    with path.open('rb') as stream:
        info = os.fstat(stream.fileno())
        if (path.is_symlink() or info.st_uid != 0 or info.st_nlink != 1
                or not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600):
            raise ValueError('Owner configuration needs private root ownership')
        raw = stream.read(4097)
    if len(raw) > 4096:
        raise ValueError('Owner configuration is unexpectedly large')
    value = json.loads(raw)
    if (not isinstance(value, dict) or set(value) != {'schema', 'owner'}
            or type(value['schema']) is not int or value['schema'] != 1):
        raise ValueError('Unsupported owner configuration')
    return value['owner']


def set_owner(name, path=CONFIG, lookup=pwd.getpwnam, reader=read_owner):
    account(name, lookup)
    if path.exists() or path.is_symlink():
        if reader(path) != name:
            raise ValueError('An existing owner needs an explicit administrator migration')
        return False
    path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    info = path.parent.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
        raise ValueError('Owner policy directory needs root ownership')
    descriptor, temporary = tempfile.mkstemp(prefix='.owner-', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'w') as stream:
            json.dump({'schema': 1, 'owner': name}, stream, indent=2)
            stream.write('\n');stream.flush();os.fsync(stream.fileno())
        # The command is an initial install operation. Never replace a policy
        # published by another administrator while this process was preparing.
        os.link(temporary, path)
    finally:
        os.unlink(temporary)
    return True


def kernel_arguments():
    """Group double-quoted arguments and preserve literal apostrophes and backslashes."""
    words = re.findall(r'(?:[^" \t\r\n]|"[^"]*"?)+', Path('/proc/cmdline').read_text())
    # Remove quotes around a complete argument or value, never inside a name.
    return [re.sub(r'(^|=)"([^"]*)"$', r'\1\2', word) for word in words]


def prepare_login():
    tokens = kernel_arguments()
    live = 'boot=live' in tokens
    if live:
        choices = [token.partition('=')[2] for token in tokens if token.startswith(('username=', 'live-config.username='))]
        name = choices[-1] if choices else 'user'
    else:
        name = read_owner()
    account(name)
    subprocess.run(['/usr/bin/karyo-profile-runtime', 'enable'], check=True)
    login = ['/usr/bin/karyo-main-login', 'enable', name]
    if not live:
        login.append('--include-families')
    subprocess.run(login, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest='operation', required=True)
    choose = commands.add_parser('set-owner');choose.add_argument('account')
    commands.add_parser('prepare-login')
    args = parser.parse_args()
    if os.geteuid() != 0:
        print('karyo-linux-owner: run as root', file=sys.stderr);return 1
    try:
        if args.operation == 'set-owner':
            set_owner(args.account)
            print('Initial owner policy configured; graphical activation occurs at boot.')
        else:
            prepare_login()
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('karyo-linux-owner: ' + str(error), file=sys.stderr);return 1
