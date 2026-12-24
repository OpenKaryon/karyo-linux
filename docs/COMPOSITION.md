# Declarative installed composition

The optional `karyo-linux-composition` package consumes a generated root-owned
plan under `/etc/karyo-linux/composition`. Builder owns the YAML frontend; the
installed runtime consumes bounded JSON and explicit file payloads, with no YAML
interpreter or distribution-specific service dependencies.

An installer-bound person uses the trusted initial owner policy. Additional people
are independent DE families, created by `UserProvisioner`; child workspaces use
`AccountProvisioner`. Every account has its own home, application data and existing
DE context. Ordinary desktops within a workspace share that context. Application
packages remain installed once system-wide; menu visibility is not an execution
sandbox. Installed desktop/autostart IDs are obtained from dpkg, never guessed
from an application title. Declared roles extend the demonstration role policy.
An optional selected catalog hides unlisted system applications in that workspace;
explicit hidden launcher IDs or package launcher cohorts remain hidden everywhere.
Workstation roles keep the runtime's rootless container setup in a selected
catalog unless the role policy or an explicit hide excludes it.

Automatic initialization creates the initial person's unprotected/shared-password
workspaces. New people and separately protected workspaces remain pending until
the administrator runs:

```sh
sudo karyo-linux-composition configure --user owner --workspace research
```

The command asks twice without echo only when creating an account that needs
a password. Enter one nonempty line of up to 1024 UTF-8 bytes without NUL or
carriage returns. Correct invalid input and run the command again. Validation
happens before the creation receipt is written. For a verified existing account
the command skips both the prompt and standard input, preserves the password
and reports `"password_set": false` in the JSON result.

If a different workspace has an unfinished creation receipt, a successful
`configure` reports the number of affected workspaces in `pending_review`.
An unfinished owner blocks its whole family. Inspect those receipts before
retrying initialization. The selected workspace must always be settled, and
unexpected account identities or invalid receipts still stop configuration.

Trusted automation can use `--password-stdin` with the DE bounded input protocol.
Keep the password out of argv, the plan, logs and installation media. The same chosen
workspace password protects fscrypt recovery/unlock. The plan selects `keep` or
`close` on leaving through existing DE lifecycle handling. There is no plaintext
fallback if fscrypt configuration or filesystem support is unavailable.

The filesystem must already support fscrypt v2. Initial file seeding and handlers
run while a newly encrypted home is open, before account activation and key lock.
Runtime does not change encryption features of an existing filesystem. For encrypted
plans the installer checks that Calamares just formatted the root and any
separate home partition on a dedicated disk. Before mounting, it checks block
devices and filesystem UUIDs, enables the ext4 encrypt feature where needed
and verifies the result. Unconfirmed or reused partitions are rejected.
Before a new encrypted child is staged, runtime inspects the actual mounted ext4
device and requires its encrypt feature. It can initialize missing filesystem
metadata, but feature preparation remains explicit and there is no conversion of
populated home directories. An unmet storage preflight does not leave a pending
account-creation receipt.

Builder's fixed chroot hook calls `apply-system` after package installation. This
applies declared unit masks before first boot and selects the maintained password
PAM profile when encrypted children are declared. It initializes missing global
fscrypt configuration without replacing an existing administrator file. No command
text comes from YAML. The runtime package itself performs no install-time action.
The image stage validates the global v2 configuration and maintained PAM profile;
it does not claim that the build chroot is an installed filesystem mountpoint.
Filesystem metadata is initialized at protected workspace setup, including root
metadata for login protectors when the home directory uses a separate mount.

When Docker's upstream rootless setup tool is installed, an ordinary workstation
session can perform its first user setup through the packaged autostart entry.
Eligibility uses the DE workstation setting, including opaque generated catalog
roles. Existing user Docker contexts are retained. The daemon remains in that
session's DE service/network view; this is not a host-global daemon setup.

Private root-only intent/created/complete receipts capture account UID/GID and home
device/inode. Ambiguous interrupted creation is retained for administrator review;
existing unrelated accounts are never adopted or reset. Completed setup verifies
identity but preserves later password, label, file and application-policy edits.
Provisioned files are not replaced. The generated plan takes precedence over the
automatic demonstration Workstation preset, even when setup is incomplete.

After an interrupted application policy update, retry initialization with the
same plan and package set. Setup verifies the recorded inputs and unit masks.
If the generated policy is already in place, setup resumes without rewriting
it. An outstanding write requires the original file with unchanged identity,
change time and content. A missing original, conflicting edit or incomplete
record requires administrator review. Preserve the receipts and compare the
policy with the plan before deciding how to recover.

Package-specific offline imports use declarations installed by the package under
`/usr/share/karyo-linux/composition-handlers/<reverse.dns.ID>.json`. A declaration
has `schema: 1`, `id`, `package`, `executable`, `arguments` and `network: none`.
The executable and declaration must belong to that installed package, be root
owned and not writable by users. Arguments contain exactly one `{input}` expansion
for a declared file in the destination home. Configuration cannot introduce a
command. The executable runs as the destination UID with no capabilities or GUI
bus environment and a fresh empty network namespace. A handler must implement an
offline, idempotent import; normal GUI/network activation happens later through DE.

Installing this package alone creates no accounts and starts no VPN or importer.
The prepare services call it only when a generated plan is present. Package and
native functional checks do not imply an installer or ISO acceptance result.

## Live session

Account initialization and application visibility are installed-system operations.
Only the installed preparation service requests them. A live boot skips even
a retained legacy initialization request, preserving the installer launcher and
temporary home. The fixed image policy hook still runs during image creation.

## External files

A plan with external slots requires the separate Builder export. Keep the
plaintext export off the installation medium and outside build artifacts.
Use a trusted root-only directory on temporary memory-backed storage with
mode 0700 and root-owned files with mode 0600. The binding is a consistency
check, not a signature. Discard the export after the final setup.

    sudo karyo-linux-composition initialize --seed-directory /run/seeds
    sudo karyo-linux-composition configure --user owner --workspace research --seed-directory /run/seeds

Without the matching export the runtime defers affected new accounts and
workspaces. File data is read at the home preparation callback. For encrypted
workspaces this occurs while the new home is unlocked. Completed receipts
do not need the export on later boots. Older images that already contained
plaintext payloads require replacement. This does not erase historical copies.

## Protected child installation

Composition 0.1.0-4 understands the version 2 plan generated by Builder.
A chain requires the desktop owner's protected provisioning API. Plan
version 1 must contain no chains and version 2 must contain at least one.
A missing runtime or invalid policy stops validation before provisioning.

Use the same root-only export directory as for other external inputs.
Each protected child consumes a separate `chain-<user>.<workspace>.json`
from this directory. The keys are recipe identifiers. The file pins both
package declarations and supplies reserved links, private DNS and allowed
recovery destinations. It is never a home file or an extension input.
Without the export a new protected workspace remains pending. With the
export the installer validates all reserved links and declarations before
creating accounts. A failed validation cannot start an ordinary child.

The DE binds the launch inventory before account activation. On a
subsequent initialization the installer checks the account, inventory,
group and service identities and preserves any authenticated change to
the loss policy. An interrupted or uncertain activation needs explicit
administrator review. Do not copy launch files between machines.

This enables closed startup only. Application access requires a separate
trusted owner of the exit assignment. Do not enable a production chain
until the service can guarantee that assignment across route changes.

### Diskless integration check

Use an offline compiler image containing Python 3.12+ and PyYAML, plus
the desktop test image from the matching DE checkout. Run this from
the distribution root for each guest base.

```sh
python3 -B tests/chain_install/run.py trixie ../karyo-de ../karyo-builder --compiler-image "$compiler"
python3 -B tests/chain_install/run.py resolute ../karyo-de ../karyo-builder --compiler-image "$compiler"
```

The test creates synthetic declarations and runs Builder's plan and
external export in a container. A QEMU guest without a network adapter
applies these through the installed account APIs. It creates real local
users in memory, checks missing or mismatched inputs and repeats setup
after a loss choice. The test does not run provider programs, verify an
interactive prompt or install an ISO.
