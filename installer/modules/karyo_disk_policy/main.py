# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the selected layout and account name before any disk writes."""
import re


def pretty_name():
    return 'Checking the installation layout'


def check_layout(choices):
    if not isinstance(choices, dict) or choices.get('install') != 'erase':
        raise ValueError('This preview supports only a dedicated disposable disk. '
                         'Shared, replacement and manual layouts are unavailable. '
                         'Cancel installation to keep existing systems and data.')


def check_account(username):
    """Apply the account policy of karyo_target while the disk is unchanged."""
    # The target job still requires a name, so an absent one is left to it.
    if username is None:
        return
    if not isinstance(username, str) or re.fullmatch(r'[a-z_][a-z0-9_-]{0,30}', username) is None:
        raise ValueError('Account names need 1 to 31 lowercase letters, digits, underscores or '
                         'hyphens and must start with a letter or underscore. '
                         'No disk was changed. Start the installer again to choose another name.')


def run():
    import libcalamares
    storage = libcalamares.globalstorage
    try:
        check_layout(storage.value('partitionChoices'))
    except ValueError as error:
        return ('Unsupported installation layout', str(error))
    try:
        check_account(storage.value('username'))
    except ValueError as error:
        return ('Unsupported account name', str(error))
    return None
