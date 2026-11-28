# Image12 development QA checkpoint

This is a local development checkpoint, not a production release or channel.
Both final version4 artifacts and their source/signature set are complete.
Standard installed observations and Workstation live observations have separate
receipts. Workstation offline installations are running; its installed Home/Work
and network lifecycle matrix is still open. Earlier results remain attached to
their original images in QA_REPORT_IMAGE10.md and QA_REPORT_IMAGE8.md.

## Exact artifacts

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| karyo-linux-0.1.0-dev.20261128.4-amd64.iso | 2103259136 | 3f5f4baa62e16cef48b8f105c966e540e58ece7f570b8b840de790d0565e5053 |
| karyo-linux-workstation-0.1.0-dev.20261128.4-amd64.iso | 2634520576 | 92956deaae43b760d52ff9f42a7ecbd14e190827d94bc99a63dc48f00967a4e3 |
| karyo-linux-0.1.0-dev.20261128.4-sources.tar.zst | 5365131689 | 3872cb3952b6f03a66049e18da9e3f9226daaeede55789b2885791733423dc0e |

VALIDATION_IMAGE12_ARTIFACTS.json binds these hashes to both complete shipped-
binary source maps, the exact source/notices companion and 3775 independent
decompressed file hashes. The detached QA signature covers both ISOs and the
source archive. Its public fingerprint is
46501CCF60FE4A99DD5080A68BB95B601EB19146; verification also passed using the
exported public key in a separate empty GPG home without any secret key.
This temporary identity does not establish production publisher trust.

The recipe source is 14784383955e172f9113811aa880ecd4e627a1e3 and Builder source
is b3a125d6e10070f8e6ea98891c8110a149eb63e6. The unchanged binary-repository
producer is 11b6d9d046cee6b53b0fe0369645de7ca81faa7d, with corrected profiles
from 54edad9436a5355913a7bc7b4b955bd35ab24a38 and retained UI source
94784cf54891ba3abe7dfa320fadfb7e6b68b892. A later documentation commit is not
substituted for the actual source that produced these binaries.

## Current observed matrix

| Path | Observed scope |
| --- | --- |
| Exact Standard contents | 1174 installed plus 13 archive-only binary controls, exact versions, signed complete offline archive, clean ordinary caches/indexes and 672 Debian source identities; no unresolved mappings |
| Exact Workstation contents | 1214 installed plus 11 archive-only controls, exact versions, signed archive, cleanup and 689 Debian source identities; no unresolved mappings |
| Final live BIOS/UEFI, both editions | Actual Home, first ordinary Terminal, opaque branded installer entry and reviewed themed GRUB/Plymouth frames; enforced live Secure Boot and automatic virtio DHCP/Home DNS/HTTPS on both UEFI guests |
| Standard BIOS installation | Fresh offline MBR/ext4 target, ISO-free password Home/dock Terminal, 1175 exact installed identities, one ordinary reboot, unchanged user file and normal shutdown |
| Standard UEFI installation | Fresh offline GPT/ESP/ext4 target; exact installer-produced firmware variables retained, actual registered Karyo shim entry selected; SecureBoot1/SetupMode0/integrity before and after ordinary reboot, retained file and normal shutdown |
| Standard idle window | Seven empty-desktop samples over 31.6 seconds, median 474.7 MiB by MemAvailable in a 3 GiB TCG guest; conservative Files name-only flag retained with verified windowless DBus-service qualification |
| Workstation installed target | Both offline installations running; completion, installed login/reboot, roles/apps and the full VPN/DNS lifecycle are not accepted by this report yet |
| Signed profile update | Genuine earlier Standard BIOS/Workstation UEFI installations updated without reinstall to the corrected cohort, preserving accounts/configurations/files across ordinary reboot; distinct Work contexts observed, no connectivity qualification |
| Presets and user defaults | Separate native signed preset/shared-dependency/data preservation, browser defaults and owner-palette receipts; these do not replace current-image runtime or physical device observations |

Read VALIDATION_STANDARD12_LIVE.json, VALIDATION_WORKSTATION12_LIVE.json,
VALIDATION_STANDARD12_BIOS_INSTALL.json and VALIDATION_STANDARD12_UEFI_INSTALL.json
for exact actors, inputs and boundaries. VALIDATION_PROFILE_UPDATE11.json keeps
the real previous installation hashes and signed update manifests. No result
from a previous image is silently reassigned to a new whole-image runtime path.

## Open final Workstation acceptance

Finish both offline installations, boot their own disks without the installation
ISO and observe ordinary Home/Work entry, exact installed packages, distinct
network and resolver objects, user-file retention, reboot and shutdown. Preserve
the installer-created UEFI entry and read actual Secure Boot state.

Exercise cold start without physical carrier followed by ordinary automatic
attachment; then Home and Work applications, Bitwarden in both menus, stock
WireGuard/OpenVPN and Work external_provider, browser SSO, private DNS, nonce-verified
TCP/UDP, selected Work exit, disconnect/reconnect, public DNS restoration and
rootless payload. One active VPN per desktop, independent simultaneous VPNs
across desktops. No host DHCP/DNS repair is counted as automatic recovery.

The earlier image10 Home DNS teardown failure and its controlled QA-only
correction are retained in QA_REPORT_IMAGE10.md and its network receipt. The
fixed source/package cohort and signed update passed their own checks; final
installed network acceptance remains open until actually observed here.

## Known boundaries

- The current VPN functional endpoints use IPv4. End-to-end IPv6 connectivity
  and dual-stack physical-carrier behavior are not qualified by this matrix.
- Both final live editions retain a long black splash-to-Home handoff in shared
  TCG runs. BIOS help text clips at 640x480. Reviewed samples did not show the
  prior font lookup warning or OS console fragments between GRUB and Home;
  this does not qualify unsampled intervals or physical performance.
- Earlier intermittent main-profile preparation and first pinned-window issues
  remain explicit. Passing current ordinary launches does not prove their
  universal repair. Per issue, stop after at most ten substantive solving
  attempts, record the remainder privately and continue independent work.
- Real Windows-to-VMware clipboard, files/DnD and resize remain unobserved while
  the Windows UI runtime is unavailable. Linux QMP is not a substitute.
- Physical BIOS/UEFI/hybrid graphics, Wi-Fi, camera/microphone, USB/NTFS, sound,
  brightness, lid/suspend/resume, power and external displays remain hardware
  gates. No physical or Windows-host acceptance is inferred from virtual boots.
- Earlier manual free-space installation beside preserved Debian has a separate
  copied-disk receipt. Automatic adjacent-OS detection, resizing, Windows dual
  boot and encryption are not accepted by it or these empty-disk installations.
- The independently maintained IDE artifact is deferred. No placeholder, private
  overlay, personal account/enrollment or signing secret is included. Shared
  applications are installed once, with per-desktop state and services.

Measured ISO/rootfs sizes, category totals and top files/packages are retained
in each size report. Regular-path totals, package Installed-Size and installed
filesystem allocation are different measurements. Original licenses/notices
and source-view limits remain explicit. Independent bit-identical rebuilds are
not demonstrated. Wine/Darling inputs are frozen; no compatibility expansion
is claimed by this checkpoint.
