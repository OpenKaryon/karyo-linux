# SPDX-License-Identifier: GPL-3.0-or-later
"""Retain native Debian bootloader maintenance after Calamares deployment."""


def arguments(firmware, bootloader):
    if firmware == 'efi':
        return ['/usr/libexec/karyo-linux/grub-platform', 'efi']
    if firmware != 'bios':
        raise ValueError('Unsupported installer firmware type')
    # Match upstream's deliberate BIOS "no bootloader" selection.
    if bootloader is None or bootloader.get('installPath') is None:
        return None
    device = bootloader['installPath']
    if not isinstance(device, str) or not device.startswith('/dev/'):
        raise ValueError('The installer did not select a BIOS installation device')
    return ['/usr/libexec/karyo-linux/grub-platform', 'bios', device]


def pretty_name():
    return 'Configuring bootloader updates'


def run():
    import libcalamares
    try:
        argv = arguments(libcalamares.globalstorage.value('firmwareType'),
                         libcalamares.globalstorage.value('bootLoader'))
        if argv is not None and libcalamares.utils.target_env_call(argv) != 0:
            raise RuntimeError('Debian bootloader maintenance setup failed')
        return None
    except (OSError, ValueError, RuntimeError) as error:
        return ('Bootloader update configuration failed', str(error))
