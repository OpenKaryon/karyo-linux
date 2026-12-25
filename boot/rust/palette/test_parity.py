# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold the existing palette follower to the table that the Rust model reproduces.

Only synthetic cases run. Every seam to the machine is mocked, and the modules
that could reach it are taken away, so a missed seam fails instead of acting.
"""
from copy import deepcopy
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

here = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # Imports leave no cache beside the sources.
sys.path[:0] = [str(here.parents[1]), str(here.parents[2] / 'platform')]
import boot_palette_sync
from boot_palette_reader import appearance
from boot_palettes import all_themes

CONTROLS = {'{tab}': '\t', '{cr}': '\r', '{ff}': '\f', '{ls}': '\u2028', '{us}': '\x1f'}
ENDINGS = {'ok': 'ok', 'idle': 'ok', 'error': 'error', 'refused': 'error'}
FIELDS = ('phase', 'previous', 'desired', 'attempts', 'initramfs')


def records():
    """Yield keyword and remainder of each table line that is not blank or a comment."""
    for line in (here / 'parity_cases.txt').read_text(encoding='utf-8').splitlines():
        keyword, _, rest = line.strip().partition(' ')
        if keyword and not keyword.startswith('#'):
            yield keyword, rest.strip()


def assignments(text):
    return dict(word.split('=', 1) for word in text.split())


def cases():
    """Collect the runs of the table in order."""
    baseline, found = {}, []
    for keyword, rest in records():
        if keyword == 'baseline':
            baseline.update(assignments(rest))
        elif keyword in ('case', 'then'):
            # The baseline sets every value, so a case forgets the run before it.
            # In a trace only the failure ends with its run.
            given = dict(baseline) if keyword == 'case' else {'fails': 'nothing'}
            found.append(SimpleNamespace(name=rest, given=given, steps=[], ending=None, after={}))
        elif keyword == 'given':
            found[-1].given.update(assignments(rest))
        elif keyword == 'steps':
            found[-1].steps = rest.split()
        elif keyword in ENDINGS:
            found[-1].ending = (ENDINGS[keyword], rest)
        elif keyword == 'after':
            found[-1].after.update({} if rest == 'unchanged' else assignments(rest))
        elif keyword not in ('theme', 'select', 'text', 'policy'):
            raise ValueError('Unknown keyword ' + keyword)
    return found


def status_text(value):
    """Return the JSON text for a status of the table, or None for no file."""
    if value == 'none':
        return None
    if value == 'list':
        return '[]'
    state = {name: text for name, text in zip(FIELDS, value.split(':')) if text != '-'}
    if 'attempts' in state:
        state['attempts'] = json.loads(state['attempts'])
    return json.dumps(state)


class SimulatedFailure(OSError):
    pass


class Machine:
    """Synthetic root state behind the seams of boot_palette_sync.

    It outlives a run, so the next one reads exactly what the existing code wrote.
    """
    def __init__(self):
        self.given, self.steps = {}, []
        self.marker = self.theme = self.status = None

    def set(self, values):
        for key, value in values.items():
            if key == 'marker':
                self.marker = None if value == 'none' else value + '\n'
            elif key == 'theme':
                self.theme = value
            elif key == 'status':
                self.status = status_text(value)
            else:
                self.given[key] = value

    def state(self):
        record = self.status and json.dumps(json.loads(self.status), sort_keys=True)
        return self.marker, self.theme, record

    def attempt(self, step):
        self.steps.append(step)
        if step == self.given['fails']:
            raise SimulatedFailure('Simulated failure: ' + step)

    def private_read(self, path, limit=8192):
        if path is boot_palette_sync.POLICY:
            return 'KARYO_BOOT_APPEARANCE=' + self.given['policy'] + '\n'
        return self.marker if path is boot_palette_sync.MARKER else self.status

    def publish(self, path, data):
        if path is boot_palette_sync.MARKER:
            self.attempt('adopt')
            self.marker = data
        else:
            self.attempt(json.loads(data)['phase'])
            self.status = data

    def run(self, argv, timeout=30):
        if argv == [boot_palette_sync.CHOOSER]:
            if 'select' in self.steps:
                self.steps.append('verify')
        elif argv[0] == boot_palette_sync.CHOOSER:
            self.attempt('select')
            if self.given['fails'] != 'verify':  # Otherwise the request is ignored.
                self.theme = argv[1]
        elif argv == ['/usr/sbin/update-initramfs', '-u', '-k', 'all']:
            self.attempt('rebuild')
        else:
            raise AssertionError(f'Unexpected command {argv}')
        return self.theme

    def confirm(self, theme):
        self.attempt('confirm')
        if theme != self.theme:
            raise AssertionError('Confirmed a theme that is not selected')

    def execute(self, check=False):
        given, self.steps = self.given, []
        with patch.multiple(
                boot_palette_sync, fcntl=None, os=None, subprocess=None, tempfile=None,
                MARKER=SimpleNamespace(exists=lambda: self.marker is not None),
                STATUS=SimpleNamespace(exists=lambda: self.status is not None),
                Path=lambda *parts: SimpleNamespace(is_file=lambda: given['packaged'] == 'yes'),
                kernel_arguments=lambda: ['boot=live'] if given['medium'] == 'live' else ['quiet'],
                owner_theme=lambda: None if given['owner'] == 'none' else given['owner'],
                private_read=self.private_read, publish=self.publish,
                run=self.run, confirm=self.confirm):
            try:
                return 'ok', boot_palette_sync.synchronize(given['operation'], check)
            except (OSError, ValueError) as error:
                return 'error', str(error)


class Parity(unittest.TestCase):
    def test_names_and_choices_match_the_table(self):
        self.assertEqual([rest for keyword, rest in records() if keyword == 'theme'],
                         list(all_themes()))
        for keyword, rest in records():
            if keyword == 'select':
                theme, accent, hour, expected = rest.split()
                settings = ''.join(f'{key}={value}\n' for key, value in
                                   (('theme', theme), ('accent', accent)) if value != '-')
                with self.subTest(rest):
                    values = appearance('[Appearance]\n' + settings)
                    self.assertEqual(boot_palette_sync.selection(values, int(hour)), expected)

    def test_policy_text_reads_as_the_table_says(self):
        lines = []
        for keyword, rest in records():
            if keyword == 'text':
                lines.append(rest)
            elif keyword == 'policy':
                text, lines = '\n'.join(lines), []
                for name, character in CONTROLS.items():
                    text = text.replace(name, character)
                with self.subTest(text):
                    try:
                        reading = 'automatic' if boot_palette_sync.automatic(text) else 'disabled'
                    except ValueError as error:
                        reading = 'error ' + str(error)
                    self.assertEqual(reading, rest)
        self.assertEqual(lines, [])

    def test_runs_end_as_the_table_says(self):
        self.assertTrue(cases())
        machine = Machine()
        for case in cases():
            with self.subTest(case.name):
                machine.set(case.given)
                expected = deepcopy(machine)
                expected.set(case.after)
                if machine.given['operation'] == 'sync':
                    # The timer first asks without locks, which must change nothing.
                    self.assertEqual(machine.execute(check=True),
                                     ('ok', None) if case.steps else case.ending)
                    self.assertEqual(machine.steps, [])
                self.assertEqual(machine.execute(), case.ending)
                self.assertEqual(machine.steps, case.steps)
                self.assertEqual(machine.state(), expected.state())


if __name__ == '__main__':
    unittest.main()
