# SPDX-License-Identifier: GPL-3.0-or-later
"""Run only in the throwaway kernel guest. Never operate on a host login."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace

from composition_runtime import Composition
from karyo_profiles.chain_inventory import schedule, prepare_login
from karyo_profiles.chain_provision import verify_installed
from karyo_profiles.credentials import LocalAccounts
from karyo_profiles.storage import ConfigStore


def main():
    if ('karyo_chain_test=disposable' not in Path('/proc/cmdline').read_text().split()
            or Path('/proc/1/comm').read_text().strip() not in ('init', 'sh', 'dash')
            or os.getpid() == 1 or set(os.listdir('/sys/class/net')) != {'lo'}
            or os.getcwd() != '/lab' or not __debug__):
        raise RuntimeError('Expected the diskless test guest')
    for folder in ('/home', '/var/mail', '/var/log', '/root'):
        Path(folder).mkdir(parents=True, exist_ok=True)
    for folder in Path('decl').iterdir():
        shutil.copytree(folder, Path('/usr/share/karyo') / folder.name)
    subprocess.run(['/usr/sbin/useradd', '-m', '-U', '-s', '/bin/bash', 'qaowner'], check=True)
    accounts = LocalAccounts()
    owner = accounts.account('qaowner')
    store = ConfigStore()

    def setup(seeds):
        return Composition(Path('/lab/plan'), Path('/run/setup'), owner, store=store,
                           seed_directory=Path('/lab/export') if seeds else None)

    assert setup(False).initialize()['pending_external'] == 1
    assert accounts.account('qaguarded', missing_ok=True) is None
    regular = accounts.account('qaregular')
    assert not store.settings(regular.name).vpn_chain
    print('PASS protected child pending and ordinary child installed', flush=True)
    payload = Path('/lab/export/chain-person.lab.json')
    data = payload.read_bytes()
    row = json.loads(data)
    row['inner_sha256'] = '0' * 64
    payload.write_bytes(json.dumps(row).encode())
    try:
        setup(True)
    except (PermissionError, ValueError):
        pass
    else:
        raise AssertionError('Changed package accepted')
    assert accounts.account('qaguarded', missing_ok=True) is None
    payload.write_bytes(data)
    assert setup(True).initialize()['pending_external'] == 0
    account = accounts.account('qaguarded')
    assert accounts.expiry_day(account.name) != 1 and Path(account.home).is_dir()
    conf = store.settings(account.name)
    assert conf.workstation and conf.vpn_chain.outer_loss == conf.next_outer_loss == 'block'
    assert conf.vpn_chain.exit_group == 'qa-exit' and store.ownership().owner(account.name) == owner.name
    with store.locked():
        verify_installed(store, account, conf)
    assert not any(b'group.test' in p.read_bytes() for p in Path(account.home).rglob('*') if p.is_file())
    print('PASS real account, package verification and private launch metadata', flush=True)
    schedule(store, account, 'direct-inner-only', lambda: account)
    with store.locked():
        updated = prepare_login(SimpleNamespace(store=store), account, store.settings(account.name))
        assert updated.vpn_chain.outer_loss == 'direct-inner-only'
    assert setup(False).initialize()['pending_external'] == 0
    assert setup(True).initialize()['pending_external'] == 0
    assert store.settings(account.name) == updated and accounts.account('qaregular') == regular
    print('PASS repeat initialization retained user choice and adjacent identity', flush=True)


if __name__ == '__main__':
    main()
