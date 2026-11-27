# Installed package updates

Karyo uses native signed APT packages for desktop components, distribution policy
and capability presets. The configured archive must provide the selected newer
versions before an update is planned. The carried installation-media archive is
an immutable input; an explicit newer signed snapshot or published channel
provides subsequent Karyo versions. Normal Debian security sources remain active.

Inspect a selected component or preset transaction before applying it:

```sh
sudo apt-get update
apt-get --simulate --no-remove install karyo-preset-everyday karyo-linux-system-defaults karyo-linux-installer
sudo apt-get --no-remove install karyo-preset-everyday karyo-linux-system-defaults karyo-linux-installer
```

These commands update the named installed components and install missing
requirements of the selected preset. A whole edition transaction uses the
reviewed package selections in that edition's recipe. APT supplies the resolver,
signature checks, dependency decisions and dpkg conffile handling. Review local
configuration choices through native dpkg prompts. Preset removal and a separate
autoremove plan follow the policy described in PRESETS.md.

An archive source uses a dedicated keyring and Signed-By. Retain the established
archive trust when applying an update; do not convert the source into a trusted
unsigned local directory. Public channel URLs and a release signing identity are
publication inputs, not hardcoded addresses inferred from a local preview.

## Administrator and desktop mount views

Each desktop has its own service and mount context. A medium mounted inside
Home can be visible to the terminal there while remaining outside a system
service's view. A system update job must obtain its signed archive in its own
mount context. The native QA transaction mounts its read-only update medium in
the system view before invoking APT. This administrative shared-system update
does not alter per-desktop network, DNS or mount isolation.

## Observed installed upgrade

[The actual two-firmware run](VALIDATION_INSTALLED_COHORT_UPGRADE.json) starts
from genuine offline BIOS/MBR and UEFI/GPT installations of the desktop preview.
The later signed Standard cohort updates installer version 0.1.0-4 to 0.1.0-7
and adds the selected distribution/runtime dependencies. Both systems retain
1167 installed package/architecture identities without automatic removal.

The ordinary account rows, existing desktop metadata, a user-owned note and a
locally edited administrator boot conffile match before and after installation.
Both machines then perform a normal reboot with a different boot identity, reach
Home and terminal, pass their native postboot checks and shut down through ACPI
with exit zero. The original checks and their corrected read-only observers are
retained separately; an observer failure is not relabelled as a successful unit.

This records an installed Standard-base update path. The separate
Workstation observation in VALIDATION_WORKSTATION_UPGRADE.md extends preservation
and postboot checks to real Home/Work accounts, ordinary application launch and
DNS in distinct namespaces. It does not establish Lab protection or
active VPN lifecycle on a final clean Workstation image. Final image acceptance,
the explicitly limited manual-alongside case and physical/Secure Boot checks
retain their own reports and open gates.
