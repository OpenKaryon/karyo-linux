# SPDX-License-Identifier: GPL-3.0-or-later
"""One ordinary Work user's first rootless Docker setup, using upstream tools."""
import fcntl
import json
import os
from pathlib import Path
import pwd
import subprocess
import sys
import tempfile

LOG_NAME = 'rootless-setup.log'
# Keep the end of a timed-out run, where the stalled step is reported.
PARTIAL_LIMIT = 64 * 1024
# A drop-in, socket or enablement link is a user choice even without the unit.
UNITS = ('docker.service', 'docker.service.d', 'docker.socket', 'default.target.wants/docker.service')


def xdg_directory(name, default):
    """Empty means unset, and the XDG specification ignores relative values."""
    value = os.environ.get(name, '')
    return Path(value) if os.path.isabs(value) else default


def configured(home, config, runtime):
    """Find any Docker setup of this user, without judging whether it works.

    Default locations count even when a variable selects another directory: the
    setup may be older than the variable, or the user manager may not share it.
    """
    data = home / '.local/share'
    roots = (config, home / '.config', xdg_directory('XDG_DATA_HOME', data), data)
    paths = [home / '.docker', runtime / 'docker.sock', *(root / 'docker' for root in roots)]
    paths += [root / 'systemd/user' / unit for root in (*roots, runtime) for unit in UNITS]
    return any(os.path.lexists(path) for path in paths) or any(
        os.environ.get(key) for key in ('DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_CONFIG'))


def publish(path, value):
    fd, temporary = tempfile.mkstemp(prefix='.rootless-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(value, stream);stream.write('\n');stream.flush();os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)


def record(log, output):
    """Append, so output from an earlier reviewed attempt is preserved."""
    with log.open('ab') as stream:
        stream.write(output)


def retained(intent, log):
    """Accept a finished decision; anything else needs review, never a retry."""
    phase = None
    try:
        with intent.open('rb') as stream:
            raw = stream.read(4097)
        # The start of a longer record can look like a decision; do not trust it.
        value = json.loads(raw) if len(raw) <= 4096 else None
        if isinstance(value, dict) and type(value.get('schema')) is int and value['schema'] == 1:
            phase = value.get('phase')
    except (OSError, ValueError, RecursionError):
        pass
    if phase in ('complete', 'existing-configuration'):
        return 'Existing container setup decision retained'
    if phase == 'started':
        problem = 'An earlier setup was interrupted'
    elif phase == 'needs-review':
        problem = 'An earlier setup failed'
    else:
        problem = 'The recorded setup state is unreadable or unsupported'
    raise RuntimeError(f'{problem}; it will not be retried automatically. Review {log} (if present) '
                       f'and any Docker files, then move {intent} aside to allow a new decision')


def initialize(home, config, state, runtime, *, run=subprocess.run):
    """Never reselect a Docker context or modify an existing Docker installation."""
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (state / 'rootless.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        intent = state / 'rootless.json'
        log = state / LOG_NAME
        # A decision made before XDG_STATE_HOME was set stays in the default directory.
        for folder in (state, home / '.local/state/karyo-linux'):
            if os.path.lexists(folder / intent.name):
                return retained(folder / intent.name, folder / log.name)
        if configured(home, config, runtime):
            publish(intent, {'schema': 1, 'phase': 'existing-configuration'})
            return 'Existing Docker configuration retained; automatic setup skipped'
        publish(intent, {'schema': 1, 'phase': 'started'})
        try:
            # Keep the upstream tool on the same XDG defaults used for discovery.
            environment = os.environ.copy()
            for key in ('XDG_CONFIG_HOME', 'XDG_STATE_HOME', 'XDG_DATA_HOME'):
                if key in environment and not os.path.isabs(environment[key]):
                    del environment[key]
            try:
                result = run(['/usr/bin/dockerd-rootless-setuptool.sh', 'install'],
                             env=environment, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=120, check=False)
            except subprocess.TimeoutExpired as error:
                record(log, (error.stdout or b'')[-PARTIAL_LIMIT:])
                raise
            record(log, result.stdout or b'')
            if result.returncode:
                raise RuntimeError('Upstream rootless setup failed; see ' + str(log))
            socket = runtime / 'docker.sock'
            if not socket.is_socket():
                raise RuntimeError('Upstream setup did not publish the user Docker socket')
            publish(intent, {'schema': 1, 'phase': 'complete'})
            return 'Rootless Docker configured for this Work account'
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            publish(intent, {'schema': 1, 'phase': 'needs-review'})
            raise


def main():
    if sys.argv[1:]:
        print('Usage: karyo-workstation-containers', file=sys.stderr);return 2
    try:
        uid = os.getuid()
        if uid != os.geteuid() or not 1000 <= uid < 65534:
            raise ValueError('Container setup needs an ordinary Work account')
        from karyo_profiles.storage import ConfigStore
        account = pwd.getpwuid(uid)
        # A generated catalog has its own opaque role. The native workstation
        # setting, rather than a cosmetic catalog name, selects container setup.
        if not ConfigStore().settings(account.pw_name).workstation:
            return 0
        if not Path('/usr/bin/dockerd-rootless-setuptool.sh').is_file():
            return 0
        home = Path(account.pw_dir);runtime = Path('/run/user') / str(uid)
        if os.environ.get('HOME') != str(home) or os.environ.get('XDG_RUNTIME_DIR') != str(runtime):
            raise ValueError('Container setup needs the current Work login environment')
        config = xdg_directory('XDG_CONFIG_HOME', home / '.config')
        state = xdg_directory('XDG_STATE_HOME', home / '.local/state') / 'karyo-linux'
        print(initialize(home, config, state, runtime));return 0
    except subprocess.TimeoutExpired as error:
        print(f'Work container setup timed out after {error.timeout} seconds; '
              f'review {state / LOG_NAME}', file=sys.stderr);return 1
    except (OSError, RuntimeError, ValueError) as error:
        print('Work container setup did not finish: ' + str(error), file=sys.stderr);return 1
