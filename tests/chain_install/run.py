# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the composition handoff without creating installation media."""
import argparse
import io
from pathlib import Path
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent


def inputs(guest, builder, image):
    src = (builder / 'src').resolve(strict=True)
    command = ['docker', 'run', '--rm', '--init', '-i', '--pull=never', '--network=none', '--read-only',
               '--security-opt=no-new-privileges', '--cap-drop=ALL', '--tmpfs', '/tmp:rw,noexec,size=40m,mode=1777',
               '--mount', f'type=bind,source={src},target=/src,readonly', '-e', 'PYTHONPATH=/src',
               image, 'python3', '-B', '-']
    data = subprocess.check_output(command, input=(HERE / 'generate.py').read_bytes(), timeout=50)
    if guest.INIT.count('main.py') != 1:
        raise ValueError('Unexpected desktop guest entry point')
    guest.INIT = guest.INIT.replace('main.py', 'exercise.py')
    buf = io.BytesIO(guest.inputs())
    with tarfile.open(fileobj=buf, mode='a') as archive:
        with tarfile.open(fileobj=io.BytesIO(data)) as generated:
            for item in generated:
                if (not item.name.startswith(('lab/plan', 'lab/decl', 'lab/export'))
                        or '..' in item.name or not (item.isdir() or item.isfile())):
                    raise ValueError('Unexpected fixture entry')
                archive.addfile(item, generated.extractfile(item) if item.isfile() else None)
        for path in (HERE.parents[1] / 'platform').glob('composition_*.py'):
            archive.add(path, arcname='lab/' + path.name)
        archive.add(HERE / 'exercise.py', arcname='lab/exercise.py')
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist', choices=('trixie', 'resolute'))
    parser.add_argument('de', type=Path)
    parser.add_argument('builder', type=Path)
    parser.add_argument('--compiler-image', required=True)
    parser.add_argument('--guest-image')
    args = parser.parse_args()
    sys.path.insert(0, str((args.de / 'profiles/tests').resolve(strict=True)))
    import run_vpn_chain_vm as guest

    payload = inputs(guest, args.builder, args.compiler_image)
    command = guest.guest_command(args.guest_image or 'karyo-qa-desktop:' + args.dist,
                                  services=False, login=True, desktop=True, uplink=False)
    result = subprocess.run(command, input=payload, stdout=subprocess.PIPE, timeout=260, check=True)
    lines = result.stdout.decode('utf-8', 'replace').splitlines()
    print('\n'.join(line for line in lines if line))
    if ('QA_PASS' not in lines or 'VERSION_CODENAME=' + args.dist not in lines
            or 'PASS repeat initialization retained user choice and adjacent identity' not in lines):
        raise SystemExit('Missing composition handoff evidence')


if __name__ == '__main__':
    main()
