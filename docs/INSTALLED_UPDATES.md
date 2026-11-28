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


## Installer revision update on accepted Standard systems

VALIDATION_STANDARD_UPDATE10.json records a later signed local-snapshot update
from installer 0.1.0-9 to 0.1.0-10 on accepted Standard image9 BIOS and UEFI
disks. Both keep their earlier explicit stock-GRUB component. Native APT ran
without a NIC or removals; exact recipe pins, ordinary account rows and captured
configuration survived. Each machine then rebooted, reached Home/Terminal
through its ordinary password login, retained the same user-owned note hash
and shut down normally with exit zero.

This installed update observation does not qualify the new installer job on a
fresh disk or an untested Workstation update. It also does not claim a newer
GRUB or desktop binary version where those inputs remained unchanged.


## Workstation installer revision update

VALIDATION_WORKSTATION_UPDATE10.json records an installed UEFI Workstation
update from installer 0.1.0-8 to 0.1.0-10 using the selected signed local archive
and ordinary authenticated Debian repositories. Native APT removed no packages.
Both account rows, desktop metadata, existing user notes and the administrator
boot conffile survived the update and one normal reboot. Ordinary Home login,
Work menu switching and Terminal launches passed; each role read its unchanged
note in a different actual app network namespace. ACPI shutdown finished with
exit zero and no OOM.

The first file-only simulation and a later read-only media-path observer error
remain retained separately. Neither required another baseline, a reinstall or
a repeat of the successful APT transaction. This does not qualify fresh
image10 installation, active VPN/DNS payload or a new bootloader version.


## Fresh installer10 targets

VALIDATION_STANDARD_IMAGE10.json separately records genuine offline installation
of unchanged Standard image10 onto fresh BIOS/MBR and UEFI/GPT disks. The new
platform job ran after the native bootloader in both cases. Subsequent ISO-free
boots confirmed the correct native GRUB maintenance package, matching payload
version, ucf and retained firmware policy without a post-install repair. Each
system completed ordinary password Home login, Terminal launch, one normal
reboot, unchanged user-file verification and normal ACPI shutdown. This extends
fresh Standard acceptance only; Workstation, Secure Boot and physical hardware
retain separate requirements.


The same fresh Standard10 UEFI installation also booted through the generic
fallback with fresh stock Microsoft OVMF variables, without target repair or
custom keys. The actual kernel reported SecureBoot1, SetupMode0 and integrity
lockdown. Stock signed shim/GRUB hashes matched the fallback, ordinary password
Home/Terminal login and the existing user file survived, and ACPI shutdown
finished with exit zero. This is installed Standard acceptance only; live,
Workstation and physical firmware still require their own observations.


## Online channel preparation

[APT_CHANNEL.md](APT_CHANNEL.md) records the small Pages archive, independent
large-application source and local signing/vault custody boundary. Builder can
prepare a verified static site with old-index/package retention. Its native
local HTTP APT acceptance is separate from a deployed channel, permanent
publisher identity or a trusted keyring already present in an ISO. No online
Karyo source is silently added by this documentation update.
