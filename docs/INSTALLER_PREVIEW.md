# Offline installer integration preview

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

The launcher uses ordinary upstream Calamares pkexec authorization, a temporary
root Xwayland permission revoked on exit, and Qt Fusion. The initial branding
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
