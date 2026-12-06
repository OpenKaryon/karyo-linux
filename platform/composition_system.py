# SPDX-License-Identifier: GPL-3.0-or-later
"""Typed image policy and explicit prerequisites for new encrypted homes."""
import json
from pathlib import Path
import re
import stat
import subprocess

from composition_files import private_read


def masked_units(directory):
    value = json.loads(private_read(directory / 'system.json'))
    if not isinstance(value, dict) or set(value) != {'schema', 'masked_services'} or value['schema'] != 1:
        raise ValueError('Invalid composition system policy')
    units = value['masked_services']
    if (not isinstance(units, list) or len(units) > 64
            or any(not isinstance(item, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.@-]{0,100}\.(?:service|socket)', item)
                   for item in units)):
        raise ValueError('Invalid composition unit mask')
    return units


def run(argv):
    result = subprocess.run(argv, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=60, env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LANG':'C.UTF-8',
                                             'DEBIAN_FRONTEND':'noninteractive'})
    if result.returncode:
        raise ValueError('Composition system prerequisite did not complete')
    return result.stdout


def image_policy(plan, directory):
    """Called by the fixed live-build chroot hook, never by package installation."""
    units = masked_units(directory)
    if units:
        run(['/usr/bin/systemctl', 'mask', '--', *units])
    if any(workspace['home_encryption'] == 'fscrypt' for user in plan['users'] for workspace in user['workspaces']):
        from karyo_profiles.encrypted_home import EncryptedHomes, HomeEncryptionError
        if not Path('/etc/fscrypt.conf').exists():
            try:
                EncryptedHomes.run('setup', '--force', '--quiet')
            except HomeEncryptionError:
                # fscrypt can write the global configuration before rejecting
                # a chroot root that is not a mountpoint. This stage needs only
                # configuration, validated below; filesystem setup is deferred.
                if not Path('/etc/fscrypt.conf').is_file():
                    raise
        run(['/usr/sbin/pam-auth-update', '--package', '--disable', 'fscrypt', '--enable', 'karyo-workspace-fscrypt'])
        EncryptedHomes.preflight()


def prepare_storage():
    """Initialize metadata only on a proven encryption-capable home filesystem."""
    from karyo_profiles.encrypted_home import EncryptedHomes
    EncryptedHomes.preflight()
    value = json.loads(run(['/usr/bin/findmnt', '--json', '--target', '/home', '--output', 'TARGET,SOURCE,FSTYPE']))
    rows = value.get('filesystems', [])
    if len(rows) != 1 or rows[0].get('fstype') != 'ext4':
        raise ValueError('This composition requires an encryption-capable ext4 home filesystem')
    device, mount = Path(rows[0]['source']), Path(rows[0]['target'])
    if not str(device).startswith('/dev/') or not mount.is_absolute():
        raise ValueError('Home storage must resolve to its real mounted block device')
    before = device.stat()
    if not stat.S_ISBLK(before.st_mode) or before.st_rdev != Path('/home').stat().st_dev:
        raise ValueError('Home storage device identity changed')
    output = run(['/usr/sbin/tune2fs', '-l', str(device)])
    features = [line.partition(':')[2].split() for line in output.splitlines() if line.startswith('Filesystem features:')]
    if len(features) != 1 or 'encrypt' not in features[0]:
        raise ValueError('Prepare ext4 encryption support explicitly before configuring this workspace')
    after = device.stat()
    if (before.st_dev, before.st_ino, before.st_rdev) != (after.st_dev, after.st_ino, after.st_rdev):
        raise ValueError('Home storage device changed during inspection')
    if Path('/home').stat().st_dev != before.st_rdev or mount.stat().st_dev != before.st_rdev:
        raise ValueError('Home storage mount changed during inspection')
    # Login protectors need root metadata even when homes use a separate mount.
    for filesystem in dict.fromkeys((Path('/'), mount)):
        metadata = filesystem / '.fscrypt'
        if not metadata.exists():
            EncryptedHomes.run('setup', str(filesystem), '--force', '--quiet')
        elif metadata.is_symlink() or not metadata.is_dir() or metadata.stat().st_uid != 0:
            raise ValueError('Existing filesystem encryption metadata changed')
