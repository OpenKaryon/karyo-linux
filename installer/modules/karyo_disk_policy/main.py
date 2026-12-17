# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the selected layout before Calamares schedules any disk writes."""


def pretty_name():
    return 'Checking the installation layout'


def check_layout(choices):
    if not isinstance(choices, dict) or choices.get('install') != 'erase':
        raise ValueError('This preview supports only a dedicated disposable disk. '
                         'Shared, replacement and manual layouts are unavailable. '
                         'Cancel installation to keep existing systems and data.')


def run():
    import libcalamares
    try:
        check_layout(libcalamares.globalstorage.value('partitionChoices'))
    except ValueError as error:
        return ('Unsupported installation layout', str(error))
    return None
