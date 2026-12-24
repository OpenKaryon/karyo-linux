# SPDX-License-Identifier: GPL-3.0-or-later
"""Follow the main Home palette using ordinary Plymouth and initramfs tools."""
import argparse
from contextlib import ExitStack, contextmanager, suppress
from datetime import datetime
import fcntl
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import sys
import tempfile

from boot_palettes import all_themes, theme_name
from owner_policy import CONFIG, account, read_owner

POLICY = Path('/etc/default/karyo-boot')
DIRECTORY = Path('/var/lib/karyo-linux/boot')
MARKER = DIRECTORY / 'plymouth-adopted'
STATUS = DIRECTORY / 'palette.json'
CHOOSER = '/usr/sbin/plymouth-set-default-theme'
PROCESSES = Path('/proc')


def automatic(text):
    selected = 'auto'
    for line in text.splitlines():
        line = line.lstrip()
        if line.startswith(('export ', 'export\t')):
            line = line[6:].lstrip()
        if line.startswith('KARYO_BOOT_APPEARANCE='):
            words = shlex.split(line, comments=True)
            if len(words) != 1:
                raise ValueError('Unsupported KARYO_BOOT_APPEARANCE assignment')
            selected = words[0].partition('=')[2]
    return selected == 'auto'


def kernel_arguments():
    """Group double-quoted arguments and preserve literal apostrophes and backslashes."""
    # Older supported session packages lack this helper in owner_policy.
    words = re.findall(r'(?:[^" \t\r\n]|"[^"]*"?)+', Path('/proc/cmdline').read_text())
    # Remove quotes around a complete argument or value, never inside a name.
    return [re.sub(r'(^|=)"([^"]*)"$', r'\1\2', word) for word in words]


def selection(values, hour):
    if set(values) != {'scheme', 'accent'}:
        raise ValueError('Unexpected appearance response')
    scheme = values['scheme']
    if scheme == 'auto':
        scheme = 'light' if 7 <= hour < 19 else 'dark'
    return theme_name(scheme, values['accent'])


def private_read(path, limit=8192):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0
                or info.st_mode & 0o022 or info.st_size > limit):
            raise ValueError('Unexpected root boot-state object')
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Boot state exceeds its bound')
    return data.decode()


def publish(path, data):
    fd, temporary = tempfile.mkstemp(prefix='.palette-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, path)
        directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def run(argv, timeout=30):
    return subprocess.check_output(argv, text=True, stderr=subprocess.PIPE, timeout=timeout).strip()


def owner_has_process(owner):
    # The login precondition is process ownership, including background jobs.
    for entry in PROCESSES.iterdir():
        if entry.name.isdigit():
            with suppress(FileNotFoundError):  # The process ended during this scan.
                if entry.stat().st_uid == owner.pw_uid:
                    return True
    return False


def owner_theme():
    if CONFIG.exists() or CONFIG.is_symlink():
        name = read_owner()
    else:
        tokens = kernel_arguments()
        if 'boot=live' not in tokens:
            return None
        choices = [token.partition('=')[2] for token in tokens
                   if token.startswith(('username=', 'live-config.username='))]
        name = choices[-1] if choices else 'user'
    owner = account(name)
    # Main login preparation rejects an account that still owns a process. Never
    # let the reader be that process while its owner is at the greeter.
    if not owner_has_process(owner):
        return None
    # Run the fixed package-owned reader without a privileged data-file read.
    p = subprocess.run(['/usr/bin/python3', '-I', '-B',
                        '/usr/lib/karyo-linux/boot_palette_reader.py'],
                       user=owner.pw_uid, group=owner.pw_gid, extra_groups=[],
                       env={'HOME': owner.pw_dir, 'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'},
                       capture_output=True, text=True, timeout=5)
    if p.returncode or len(p.stdout) > 512:
        raise ValueError('Home settings reader did not return a finite palette')
    return selection(json.loads(p.stdout), datetime.now().hour)


@contextmanager
def transaction():
    # APT/dpkg use POSIX record locks. Do not regenerate an initramfs alongside
    # an archive transaction or keep retrying a busy lock in this timer run.
    with ExitStack() as stack:
        own = stack.enter_context(open('/run/lock/karyo-boot-palette.lock', 'a'))
        fcntl.flock(own, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in ('lock-frontend', 'lock'):
            stream = stack.enter_context(open('/var/lib/dpkg/' + name, 'a'))
            fcntl.lockf(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def confirm(theme):
    images = sorted(Path('/boot').glob('initrd.img-*'))
    if not images:
        raise ValueError('There are no generated initramfs images')
    prefix = 'usr/share/plymouth/themes/' + theme + '/'
    for image in images:
        listing = set(run(['/usr/bin/lsinitramfs', str(image)], timeout=60).splitlines())
        for name in ('karyo.script', theme + '.plymouth'):
            if prefix + name not in listing:
                raise ValueError('Generated initramfs does not contain the selected palette')


def synchronize(operation, check=False):
    try:
        policy = private_read(POLICY)
    except FileNotFoundError:
        policy = ''  # The installed boot policy is automatic without this file.
    if not automatic(policy):
        if operation != 'sync':
            raise ValueError('Factory palette requires automatic boot appearance')
        return 'Administrator disabled automatic appearance'
    if not MARKER.exists():
        if operation != 'sync':
            raise ValueError('Factory palette requires an adopted Plymouth selection')
        return 'No adopted Plymouth selection'
    marker = private_read(MARKER, 128).strip()
    known = ('karyo', *all_themes())
    if marker not in known:
        raise ValueError('Unknown adopted selection')
    current = run([CHOOSER])
    state = json.loads(private_read(STATUS)) if STATUS.exists() else {}
    if not isinstance(state, dict):
        raise ValueError('Unexpected boot palette state')
    # Recover only the selection that this root-owned pending transaction made.
    interrupted = (state.get('phase') == 'pending' and state.get('previous') == marker
                   and state.get('desired') == current and current in known)
    if current != marker and not interrupted:
        if operation != 'sync':
            raise ValueError('Factory palette cannot replace an administrator selection')
        return 'Preserved administrator Plymouth selection'
    if operation == 'confirm':
        confirm(current)
        if interrupted:
            publish(MARKER, current + '\n')
        publish(STATUS, json.dumps({'phase': 'complete', 'desired': current, 'attempts': 0}) + '\n')
        return 'Selected palette is present in generated initramfs images'
    desired = theme_name('light', 'terracotta') if operation == 'factory' else owner_theme()
    if desired is None:
        return 'Waiting for a Home owner process'
    live = 'boot=live' in kernel_arguments()
    if state.get('desired') == desired:
        if state.get('phase') == 'complete' and current == desired:
            return 'Palette is already synchronized'
        attempts = state.get('attempts', 0)
        if type(attempts) is not int or not 0 <= attempts <= 3:
            raise ValueError('Invalid palette retry state')
        if attempts >= 3:
            return 'Unchanged palette retained after three failed attempts'
    else:
        attempts = 0
    if not Path('/usr/share/plymouth/themes', desired, desired + '.plymouth').is_file():
        raise ValueError('Selected packaged palette is unavailable')
    if check:
        return None  # A change is due; the caller locks and repeats every check.
    state = {'phase': 'pending', 'previous': marker, 'desired': desired, 'attempts': attempts + 1}
    publish(STATUS, json.dumps(state) + '\n')
    run([CHOOSER, desired])
    if run([CHOOSER]) != desired:
        raise ValueError('Plymouth did not select the requested palette')
    publish(MARKER, desired + '\n')
    if operation == 'factory':
        return 'Factory palette selected; caller must generate and confirm initramfs'
    if not live:
        run(['/usr/sbin/update-initramfs', '-u', '-k', 'all'], timeout=300)
        confirm(desired)
    publish(STATUS, json.dumps({'phase': 'complete', 'desired': desired, 'attempts': 0,
                              'initramfs': 'live-overlay-skipped' if live else 'confirmed'}) + '\n')
    return 'Home palette synchronized' + (' in the live overlay' if live else ' and initramfs confirmed')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('operation', choices=('sync', 'factory', 'confirm'))
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.exit(1, 'Run the palette synchronizer as root\n')
    try:
        # Most timer runs change nothing; settle those without the package locks.
        outcome = synchronize('sync', check=True) if args.operation == 'sync' else None
        if outcome is None:
            with transaction():
                outcome = synchronize(args.operation)
        print(outcome)
        return 0
    except BlockingIOError:
        print('Boot palette deferred while another package or palette transaction runs')
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('Boot palette remains pending: ' + str(error), file=sys.stderr)
        return 1
