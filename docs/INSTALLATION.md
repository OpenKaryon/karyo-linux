# Installing a development image

This guide describes the intended installation flow. Consult the QA report for
its exact image hash, edition and observed firmware/install results. An image
recipe or a successful build is not evidence that its live session or installer
works. Current final-edition acceptance is still open.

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

Open the installer from the live application menu. It uses the normal privilege
authorization flow; do not launch a second copy while the first is starting.
Choose the language, location and keyboard, then inspect the selected disk and
partition summary before confirming changes. Erase-disk installation removes
the selected disk contents. Manual partitioning and installation beside an
existing OS have their own QA gates; consult the report before relying on them.
Automatic encryption is not enabled in the current configuration.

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
