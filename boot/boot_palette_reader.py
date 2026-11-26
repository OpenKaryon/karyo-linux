#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Read only finite appearance values, as the ordinary Home account."""
import configparser
import json
import os
from pathlib import Path
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from boot_palettes import ACCENTS


def appearance(text):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.read_string(text)
    scheme = parser.get('Appearance', 'theme', fallback='light')
    accent = parser.get('Appearance', 'accent', fallback='terracotta')
    return {'scheme': scheme if scheme in ('light', 'dark', 'auto') else 'light',
            'accent': accent if accent in ACCENTS else 'terracotta'}


def read_settings(home):
    # This is the public DE's established QSettings compatibility path.
    path = home / '.config/openkaryon/desktop.conf'
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except FileNotFoundError:
        return appearance('')
    with os.fdopen(descriptor, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > 65536:
            raise ValueError('Appearance configuration must be a small regular file')
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError('Appearance configuration is unexpectedly large')
    return appearance(raw.decode('utf-8-sig'))


if __name__ == '__main__':
    if os.geteuid() == 0:
        raise SystemExit('Run the settings reader as the ordinary owner')
    try:
        print(json.dumps(read_settings(Path(os.environ['HOME']))))
    except (OSError, ValueError, configparser.Error) as error:
        print('Cannot read Home appearance: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
