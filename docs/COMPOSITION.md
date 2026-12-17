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

Automatic initialization creates the initial person's unprotected/shared-password
workspaces. New people and separately protected workspaces remain pending until
the administrator runs:

```sh
sudo karyo-linux-composition configure --user owner --workspace research
```

The command asks for the password twice without echo. Trusted automation can use
`--password-stdin` with the maintained DE bounded input protocol; never put the
password in argv, the generated plan, logs or installation media. The same chosen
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
