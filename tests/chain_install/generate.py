# SPDX-License-Identifier: GPL-3.0-or-later
"""Build synthetic owner inputs in a disposable offline Builder container."""
from pathlib import Path
import hashlib
import json
import sys
import tarfile

from karyo_builder.distribution_prepare import runtime_plan, export_seeds
from karyo_builder.distribution_recipe import load_distribution


def publish(root, name, obj, mode=0o644):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(obj, sort_keys=True).encode()
    path.write_bytes(data)
    path.chmod(mode)
    return hashlib.sha256(data).hexdigest()


def declarations(root, outer, inner):
    # This tests installed program identity only. No declared binary is executed.
    binary = '/usr/bin/dbus-send'
    worker = publish(root, 'decl/desktop-workers/' + outer + '.json', dict(
        version=1, id=outer, revision='1.0', argv=[binary], recover_argv=[binary, '--recover'],
        ready_seconds=30, cleanup_seconds=30, capabilities=['CAP_NET_ADMIN'], stop_application=True,
        resources=dict(interfaces=['qa0'], route_tables=[], rule_tables=[], route_protocols=[], nft_tables=[])))
    client = publish(root, 'decl/outer-clients/' + outer + '.json', dict(
        version=1, id=outer, worker_sha256=worker, argv=[binary]))
    service = publish(root, 'decl/inner-services/' + inner + '.json', dict(
        schema=2, id=inner, executable=binary, arguments=['{socket}'], socket='api.sock',
        workstation_only=True, environment={}, empty_config=''))
    return client, service


def main():
    root = Path('/tmp/project')
    root.mkdir(mode=0o700)
    outer, inner = 'org.example.Outer', 'org.example.Inner'
    client, service = declarations(root, outer, inner)
    base = dict(repository='https://code.example.invalid/distribution.git', ref='main',
                recipe='images/standard.json')
    children = [
        dict(id='first', title='Primary'),
        dict(id='lab', title='Research', account='qaguarded', workstation=True,
             vpn_chain=dict(outer=outer, inner=inner, exit_group='qa-exit')),
        dict(id='ordinary', title='Ordinary', account='qaregular')]
    value = dict(schema=1, system=dict(name='Example', version='0.1.0', base=base),
                 users=[dict(id='person', account=dict(installer=True), workspaces=children)])
    seed = dict(schema=1, outer_sha256=client, inner_sha256=service,
                links=dict(physical='10.24.0.0/30', carrier='10.24.0.4/30',
                           applications='10.24.0.8/30', direct='10.24.0.12/30'),
                recovery=[['tcp', '192.0.2.1', 4545]],
                dns=dict(zone='group.test', upstream='198.51.100.4', records=[['server.group.test', '192.0.2.88']]))
    publish(root, 'distribution.yaml', value)
    publish(root, 'secrets.yaml', dict(vpn_chains=dict(person=dict(lab=seed))), 0o600)
    recipe = load_distribution(root / 'distribution.yaml')[0]
    runtime_plan(recipe, root / 'plan')
    publish(root, 'plan/system.json', dict(schema=1, masked_services=[]), 0o600)
    export_seeds(root / 'distribution.yaml', root / 'secrets.yaml', root / 'export')
    with tarfile.open(fileobj=sys.stdout.buffer, mode='w|') as archive:
        for folder in ('plan', 'export', 'decl'):
            archive.add(root / folder, arcname='lab/' + folder)


if __name__ == '__main__':
    main()
