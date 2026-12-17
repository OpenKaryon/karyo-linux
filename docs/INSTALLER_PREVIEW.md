# Offline installer integration preview

## Current beta restriction

Use only a dedicated disposable disk. Erasing a disk destroys all of its data.
The layout check runs before the partition jobs and rejects alongside, replace,
manual and unknown choices. No erase operation is preselected. Erasing a disk
replaces its EFI system partition too. When installing the loader on an already
mounted ESP, the wrapper skips the extra fallback copy if EFI/BOOT exists.
On a fresh ESP the installer seeds a fallback once. Package
maintenance updates the normal bootloader without requesting extra fallback
writes. Recheck fallback boot after signed bootloader updates. Shared-disk
support requires independent boot tests on a disposable disk copy.

The installer component supplies its own fixed Calamares configuration,
branding and target job. It does not fork Calamares or copy the prototype's
mount discovery or online bootloader helpers. Configuration lives under
`/usr/share/karyo-linux/installer`, selected by Calamares 3.3.14's explicit
configuration-directory option. It does not replace Debian's settings package
files. These inputs are an implementation preview, not installation acceptance.

The sequence copies `/run/live/medium/live/filesystem.squashfs` and uses the
native partition, mount, account, locale, fstab and bootloader modules. Welcome
requires local disk/RAM/root, not internet, and neither GeoIP nor an APT package
download is included. Both GRUB binary targets and supporting tools are explicit
package dependencies. Secure Boot, LUKS/LVM and automatic alongside installation
are not accepted by this preview; first acceptance is unencrypted ext4 on the
two empty QA disk types, followed by manual partitioning.

After the selected target account exists, the own target job removes the exact
live-only prepare/autologin payload, restores the installed resolved stub
symlink and records the account through `karyo-linux-owner set-owner` inside
the target. It prepares initramfs there without launching desktop services.
The display-manager module then applies the user's distinct autologin choice.
Unexpected ordinary target accounts are retained and reported, not deleted.
No live home, application profile, VPN enrollment or browser state is copied
from the running desktop. The unpacked source is the clean image filesystem.

The initial launcher used ordinary upstream Calamares pkexec authorization, a
temporary root Xwayland permission revoked on exit, and Qt Fusion. Current
installer revisions retain that authorization and select the Karyo Qt style
explicitly; see the appearance follow-up below. The initial branding
uses opaque window colors and a simple original wordmark; final boot/desktop
artwork belongs to the separate branding stage. Actual opacity, dialog size,
authorization and partition/install/reboot behavior still need native GUI QA.
The installer binary is currently retained in the installed root but its
launcher refuses an installed-system invocation; removing that payload cleanly
is a later size/installation integration decision.

Configuration keys were checked against the Debian 3.3.14-1 package and the
upstream [partition example](https://github.com/calamares/calamares/blob/v3.3.14/src/modules/partition/partition.conf),
[welcome example](https://github.com/calamares/calamares/blob/v3.3.14/src/modules/welcome/welcome.conf)
and [command-line parser](https://github.com/calamares/calamares/blob/v3.3.14/src/calamares/main.cpp).
Those example schemas are CC0; the own payload and wordmark are GPL-3.0-or-later.
No Debian artwork or distribution helper implementation is copied.


The separate images/installer_preview.json selects both installer and owner
policy packages on the minimal live configuration. Its preview filename keeps
the karyo-linux prefix and an explicit installer suffix. It is an integration
input, not a completed Standard or Workstation release. Real graphical live
entry, offline BIOS/UEFI disk installs and reboot remain required before this
image can be accepted.


The live preparation helper restores the systemd-resolved stub symlink after
live-config. The actual third live image created its ordinary user correctly,
but runtime prerequisites rejected the regular resolv.conf copied during boot.
The image's signed package/archive checks passed; that original image did not
reach a graphical session. A diagnostic change in its temporary live overlay
is separate from acceptance of a newly built image containing this fix.

The first actual launcher invocation exposed a missing QML directory: Calamares
interprets `--config` as the whole application-data directory, not only a
settings-file location. The installer package now owns a symlink named `qml`
to `/usr/share/calamares/qml`, supplied by its ordinary Calamares dependency.
No upstream QML implementation is duplicated. The original preview remains a
failed installer-launch input; graphical Home itself booted on both firmware
types, including a BIOS guest with no NIC. An ad-hoc correction in that guest's
temporary overlay is diagnostic until the corrected package is validated.

The same native startup also requires a slideshow entry in branding.desc.
A static own wordmark supplies it; automatic log upload is disabled.

The first offline BIOS pass copied the root, configured its selected account,
owner policy and initramfs, then failed at grub-install: it could not discover
a device for /boot/grub. Native mount-module logging identified the missing
extra-mount configuration. Supply proc/sysfs, device and udev binds, private
target run and conditional EFI variables through the ordinary mount/umount
modules. No new mount discovery implementation is added. The schema follows
the upstream [3.3.14 mount example](https://github.com/calamares/calamares/blob/v3.3.14/src/modules/mount/mount.conf)
(CC0). Debian 13 supplies hwclock in util-linux-extra, now an explicit dependency;
the initial attempt lacked it and reported a separate nonfatal clock warning.
A new complete install/reboot gate remains required.

VALIDATION_INSTALLER_PREVIEW.json records the genuine v2/v3 package checks and
normal offline APT upgrades. The initial BIOS attempt copied and configured its
clean target but failed at bootloader installation. After a bounded diagnostic
mount correction, native grub-install/update-grub succeeded; the disk was
unmounted, shut down and booted without ISO to LightDM and then ordinary Home
with no NIC. This proves the diagnosed boundary and installed-owner handoff,
not a complete successful Calamares pass. A fresh image with the corrected
installer and dependency closure still needs both full installation gates.
Raw installer logs can contain generated credential hashes even for disposable
QA accounts; this receipt deliberately contains no such logs or account data.

The v3 live-engine UEFI attempt subsequently completed offline, including
native EFI installation, fallback loader, GRUB generation and all unmount jobs.
After normal shutdown, its disk and firmware variables booted without ISO or
NIC to password login, full Home and a working terminal. The original SquashFS
was unchanged by the live APT update: this closes the engine/mount diagnostic,
while the fresh image dependency-closure gate remains open.

Installer v4 extends the target's native keyboard selection with English (US)
and Russian when the four-layout limit permits. The selected layout stays first,
its variant remains aligned, and explicit group switching/unrelated options are
retained. Alt+Shift is added only when multiple layouts have no group switch.
This is initial target configuration after the native keyboard module, not a
login or package-upgrade rewrite. The same target job serves both editions;
user session.env remains higher priority in DE. Live layout defaults are a
separate image input and are not inferred from this target operation.

The upstream [keyboard configuration](https://github.com/calamares/calamares/blob/v3.3.14/src/modules/keyboard/keyboard.conf)
provides native Debian keyboard-file writing but no additional-layout default;
the small target transformation retains that native file rather than replacing
the whole keyboard module. Actual installed Settings and key switching remain
required in addition to the focused preservation cases.

## Installer appearance follow-up

Installer v5 restores the warm Karyo palette, square cell mark, proportionate
welcome artwork and primary navigation treatment. It selects the existing
public Qt style plugin and fonts explicitly, with compositor-owned window
decorations and an opaque main surface. No installer job, authorization,
partitioning or keyboard logic changes in this appearance revision.

The palette and navigation treatment are adapted from the Karyo prototype at
`dcd0fc2653ef39f95575ce68f1cdddfd2aa74e1d`; the cell geometry already exists in
this repository. Images follow the upstream
[Calamares branding contract](https://github.com/calamares/calamares/blob/v3.3.14/src/branding/default/branding.desc):
the sidebar/icon use a square asset and the welcome uses a separate wide image.
No prototype URLs, provisioning or unverified slideshow claims are imported.

The native v5 package build and existing distribution checks passed. A real
live session then showed the opaque welcome, region, keyboard, partition,
account and summary pages with readable controls, followed by normal
cancellation before disk changes. The exact package and captures are recorded
in VALIDATION_INSTALLER_APPEARANCE.json. The install-progress and finish pages
remain part of the next complete-image gate; the existing desktop ISO contains
v4 and does not acquire this appearance merely because its source was updated.

## Fresh desktop-image installation

The unchanged 941-package desktop ISO subsequently completed ordinary offline
erase-disk installations on own empty BIOS/MBR and UEFI/GPT targets. Installer
v4 and its dependency closure came directly from the source image; neither
attempt required a live installer update or manual target repair. Both native
bootloader jobs succeeded, all target mounts were gone, and All done appeared.

After normal shutdown, each same disk booted without ISO or NIC through normal
password login to Home and terminal. The initial account, sudo membership,
US/RU and Alt+Shift defaults, native resolver and APT planning, clean dpkg state
and absence of live overrides passed. Exact artifact/capture hashes and the
remaining source-cache issue are in VALIDATION_FRESH_DESKTOP_INSTALL.json.
These observations supersede the earlier fresh-source gate for that v4 preview;
manual partition, alongside, encryption and final editions remain unaccepted.


## Launcher identity

Installer revision7 uses the existing square Karyo mark in its desktop entry
and declares the standard Calamares startup window class. The branding already
selects the same mark as productIcon; the application launcher no longer asks
for a generic software-install glyph. This changes packaged metadata only and
keeps upstream Calamares, authorization and target-disk behavior unchanged.
The actual new-image title/taskbar association and progress/finish visuals still
require native observation. Upstream documents the window-icon branding field
in its [default descriptor](https://github.com/calamares/calamares/blob/calamares/src/branding/default/branding.desc).


## Branded application identity

Revision8 installs the branded entry as `calamares.desktop`, matching the
upstream window class. The earlier `karyo-install` entry had the right image
path but was displayed using the DE's download-role glyph; windows still
matched the vendor Calamares entry first. The real v7 welcome and cancellation
pages were opaque and styled correctly, but title/taskbar association did not
use the product mark. A Qt default-window-icon argument did not change that
observed association and is not added to the launcher.

The package uses the ordinary Debian `dpkg-divert` lifecycle to preserve the
vendor entry, including its future updates, and restore it on removal. It does
not modify Calamares or the DE's application matcher. This is an application
entry, not a conffile or a systemd unit. See the
[Debian diversion guidance](https://www.debian.org/doc/debian-policy/ap-pkg-diversions.html).
Native package lifecycle and actual v8 menu/window/progress/finish observations
remain required; metadata alone does not close those gates.

## Observed revision8 source image

The unchanged Standard image6 now cold-boots to Home on BIOS and UEFI without a
network interface. The ordinary menu entry, window title and taskbar all display
the product mark. The opaque warm wizard, branded progress page and finish page
were observed during a genuine offline UEFI/GPT installation. Native bootloader
completion and unmounted target partitions were checked before normal shutdown.
The disk subsequently booted without the source ISO and reached Home through an
ordinary password login.

[The scoped record](VALIDATION_STANDARD_IMAGE6.json) identifies the exact image
and captures. Independent installed package/defaults, account/sudo and live
payload removal checks passed, followed by normal shutdown. The same unchanged
image also completed an offline BIOS/MBR installation and disk-only login. Its
installed baseline passed, followed by a normal reboot, a different boot identity,
ordinary Home/terminal login and successful ACPI shutdown. Complete final-cohort
Workstation/update matrices and physical display checks remain separate. Earlier
records retain their original versions and narrower observations.


## Revision9 signed EFI installation policy

The installer now depends on Debian's `shim-signed` and
`grub-efi-amd64-signed`. Its small `grubInstall` adapter passes EFI installation
to the unchanged Debian `grub-install --uefi-secure-boot --force-extra-removable`.
Both signed payloads must exist before the adapter invokes the native tool;
missing inputs are an installation error, not an unsigned fallback. BIOS calls
retain their ordinary upstream arguments.

Debian installs the vendor shim/GRUB chain, its configuration and the matching
removable fallback chain. Calamares' separate fallback copy is disabled because
it would replace the first-stage shim with the GRUB second stage. This uses the
distribution's existing signed-install and removable-shim implementation rather
than maintaining a bootloader fork or introducing a signing key.

Current image8 artifacts retain revision8 and their original package inventories.
A new package build, ordinary BIOS and EFI installations, actual enabled-Secure
Boot target entry, and ordinary package updates remain required before revision9
can be qualified. A successful live kernel Secure Boot check alone does not
close those installed-system gates.

The [signed-EFI checkpoint](VALIDATION_SIGNED_EFI_POLICY.json) separates the
revision9 package/configuration checks from an older unchanged Standard live
kernel boot. EFI SecureBoot=1, SetupMode=0 and kernel integrity lockdown were
observed there; graphical Home was not observed. Neither observation qualifies
an installed revision9 target or replaces its required BIOS/EFI install matrix.


The unchanged Standard image9 completed both offline erase-disk installations
with installer9, native bootloader success and all target mounts released.
Both disks reached ordinary ISO-free Home/terminal and their1173-package
baseline. Its installed signed fallback chain also booted with stock enabled
Secure Boot to Home/terminal. VALIDATION_STANDARD_IMAGE9.json keeps the exact
artifact, firmware and source bindings distinct from the outstanding ordinary
GRUB platform-package update policy and other image/hardware gates.


Installer10 retains Debian's ordinary bootloader maintenance package after native Calamares deployment. A final target job selects grub-pc for the explicitly selected BIOS installation device, or grub-efi-amd64 for EFI, with persistent Debian fallback policy. These conflicting packages are offline signed-archive inputs rather than a pair installed in the live root. ucf is an explicit installer dependency. Native APT uses only the local media source, the existing payload version and --no-remove; Debian owns configuration merging, GRUB deployment and future updates. A deliberate BIOS no-bootloader selection remains untouched. No package operation occurs on the live/build host.

The underlying stock per-firmware install/reinstall components passed on both installed QA targets; this new job still requires package extraction and an actual offline install from a newly matched image. Existing image9 receipts remain unchanged and do not claim this later integration.
