# Installing a development image

> Archived integration notes: third-party names and identifiers have been
> anonymized. These placeholders are not installable package names, commands
> or a supported adapter contract. Current generic integration uses private
> NetworkManager and registered desktop workers.


This guide describes the intended installation flow. Consult the QA report for
its exact image hash, edition and observed firmware/install results. An image
recipe or a successful build is not evidence that its live session or installer
works. Current qualification is development QA: completed virtual paths and
open external gates are listed separately in the current report.

## Identify the image

Standard and Workstation filenames begin with `karyo-linux-`. Workstation adds
its own package selection and Home/Work defaults; it is not a different Debian
base. Use the inventory and resolved-input manifest supplied beside that exact
ISO. A postponed external application is not silently replaced by a placeholder.

Verify the ISO against the accompanying SHA256SUMS before writing media. On
Windows, `Get-FileHash -Algorithm SHA256 -LiteralPath <ISO>` computes the digest;
on Linux, run `sha256sum -c SHA256SUMS` from the artifact directory. A matching
checksum detects a changed file but does not authenticate its publisher. Verify
the checksum signature with the separately established signing-key fingerprint
when a signed release bundle is provided. The APT archive signing key and an
ISO checksum signature are distinct inputs.

## Boot the live system

Writing an ISO replaces the selected USB device contents. Select that device
carefully and keep needed files elsewhere. Boot the same firmware mode intended
for the installation: BIOS for a legacy installation, UEFI for an EFI one. A
successful ordinary OVMF run does not establish Secure Boot support; use the
reported Secure Boot qualification for the particular image.

The live session should enter Home and provide the Karyo Linux installer from
the application menu. Installation uses the filesystem already carried on the
medium and does not require downloading the desktop. A working internet
connection is useful for later updates but is not an installation prerequisite.
A console login or a failed desktop is a failed live-entry gate, not the normal
installer interface. Preserve the relevant boot report rather than bypassing
that failure and calling the original image accepted.

## Use the installer

Use a new empty virtual disk dedicated to this test. Detach other disks and
disable physical disk passthrough before booting. The current installer allows
only **Erase disk**. It deletes every partition on the selected disk, including
any EFI system partition. Manual partitioning, replacement and installation
beside another system are disabled.

Open the installer once from the live application menu. Choose the language,
location and keyboard. Compare the disk model, capacity and layout in the
summary with the empty disk you created. Cancel if any detail is unexpected.

Ordinary installations do not automatically encrypt homes. A
[composition](COMPOSITION.md) that requests encrypted workspace homes requires
a newly formatted ext4 filesystem with encryption support. The workspace
password also unlocks its files. Keep a separate backup of important data.
Resetting an account password without the previous password cannot recover
the encrypted files.

Create the initial account and choose its password. Autologin is a separate
choice: it does not remove the account password or sudo authorization. The
selected keyboard remains first; the target adds US/Russian defaults when the
native layout limit permits and preserves an explicit switching shortcut.

Wait for the completion page. Allow the installer to unmount its target and use
the normal shutdown/reboot action. Remove the installation medium before the
first installed boot. A boot that still uses `boot=live` is not an installed
system check. Keep the installation source and its checksums until the first
installed login has been verified.

## First installed login and updates

Log into the account created by the installer. Standard starts with Home;
Workstation supplies its Home/Work layout through the common DE. Each desktop
has its own network, resolver, service context and application state. Merely
installing a VPN package does not enroll it or add a personal profile.

Use the normal APT sources and their signature checks for updates. For example,
`sudo apt update` refreshes metadata, and `apt list --upgradable` shows available
updates. Review the proposed APT transaction before applying it. Preset changes
are explicit operations; reinstalling a defaults package is not a request to
reset browser data, account settings or existing desktops. The carried offline
archive can supply its captured versions, not future updates absent from that
medium. The image does not promise that an unpublished online archive already
exists.

The release report must separately identify any remaining physical hardware,
Windows-host integration, firmware and update limits. VM results do not qualify
a laptop camera, wireless device, suspend cycle or hybrid GPU.


## Observed manual free-space case

The image6 Standard installer completed a manual offline installation in free
space beside a separate existing Debian system on an own UEFI QA disk.
The existing 124MiB FAT16 EFI partition did not meet the installer's current
300MiB/FAT32 requirement; a new512MiB FAT32 EFI partition and a new ext4 root
were created in free space instead. No existing root was resized or formatted.
The original three partition identities/geometries and eight critical files,
including original EFI loaders, matched their pre-installation records.

Both installed kernels booted from their own roots without the source ISO.
Karyo's package/account/defaults baseline passed through ordinary console login,
but its first graphical login returned to the greeter and is not accepted.
The original Debian boot, retained SSH identity, account and file hashes passed,
followed by normal shutdown. These are separate observations, not a successful
graphical dual-boot release claim.

The installer did not add a neighboring Debian menu entry to Karyo GRUB in this
case. Original-OS boot was selected explicitly through a one-time QA firmware
entry pointing to its verified old EFI loader; Karyo remained first in the
normal firmware order. Automatic neighbor detection, resizing, Windows dual
boot and Secure Boot therefore remain separate gates. See
`VALIDATION_MANUAL_ALONGSIDE_IMAGE6.json` for the precise boundaries.


## Historical image8 qualification

Standard 0.1.0-dev.20261127.3 passed fresh offline BIOS/MBR and UEFI/GPT erase
installations, source-ISO-free password login, Home/terminal, installed baseline,
normal menu reboot with retained data and normal shutdown on both firmware modes.
A separate current manual replacement beside preserved Debian reached graphical
Home and passed its baseline; the original Debian also booted with unchanged
selected hashes and SSH identity. Use firmware selection for the original OS:
automatic neighboring GRUB detection was not accepted. The separate copied QA
firmware and selected unchanged files do not qualify arbitrary existing disks.

Workstation image8 passed both initial offline installs, Home/Work and real
rootless container payload. Its BIOS post-reboot graphical login failed at main
network preparation even though ordinary TTY login worked. The unchanged UEFI
installation subsequently passed a complete ordinary menu Restart, password
Home/Work entry, retained files, automatic rootless container payload and menu
Shut down exit0. Shared password-manager entries were visible in both menus.
Keep this edition experimental while the BIOS path remains unresolved; UEFI
success does not qualify BIOS or the initial pinned Terminal click.

Both images and their matched source/notices archive have local QA checksums
and detached signatures. This is not a published production APT/release channel.
Consult QA_REPORT.md and the exact validation receipts before installing.


## Historical image10 qualification

The image10 Standard target completes fresh offline BIOS/MBR and UEFI/GPT
installation without a post-install repair. Both installed disks pass ordinary
password Home login, Terminal, normal reboot, retained user data and shutdown.
The same UEFI target also passes a separate stock-enabled installed Secure Boot
fallback boot. This does not qualify live/Workstation or physical Secure Boot.

The current Workstation image passes static/source checks and both no-NIC live
Home/Terminal/desktop-list/installer-start observations. Both fresh offline
installations completed and reached ISO-free password Home and ordinary Work
with distinct network/DNS contexts, native 1215-package baselines and a real
rootless container payload. Each disk also passed one normal reboot, password
Home/Work reentry, retained files and cached rootless payload. Normal shutdown
and the final network lifecycle must finish before complete acceptance. Earlier cohort results are not a
substitute. Consult the current QA_REPORT.md rather than assuming the image8
historical report describes the new image.


## Final version4 development qualification

Version 0.1.0-dev.20261128.4 has separate exact receipts for both editions:
BIOS/MBR and UEFI/GPT offline installation, ISO-free password Home entry,
ordinary reboot, retained files and normal shutdown. UEFI preserves the
installer-created firmware state and actual registered Karyo shim selection
with SecureBoot1, SetupMode0 and integrity lockdown. Consult QA_REPORT.md for
the exact hashes and independent Standard/Workstation paths.

Workstation adds Home/Work, one shared application payload with separate state,
unconfigured Bitwarden in both menus and external_provider in Work, kubectl and
rootless containers. Its stock WireGuard/OpenVPN/external_provider IPv4 observations cover
private DNS, actual traffic, selected Work exit, disconnect/reconnect, automatic
public DNS restoration, one virtual cable cycle and saved-client reboot.
They do not qualify physical Wi-Fi roaming or arbitrary provider configurations.

Known panel activation, shared-TCG live handoff and low-resolution help limits
remain visible in the report. The IDE package, real Windows-host integration
and physical devices retain their explicit deferred/external gates. These
are development QA artifacts with a temporary signing identity, not a
production online release channel.
