# Image8 development QA report

This is a local development checkpoint, not a production release qualification.
No push or public artifact/channel publication is implied. Use the supplied
checksum signature and separately established QA key fingerprint. A checksum is
not a publisher trust decision; the temporary QA signing key is not a release key.

| Path | Observation |
| --- | --- |
| Standard BIOS and UEFI | Unchanged live boot, offline erase install, installed password Home/terminal,1167-package baseline, normal reboot/data and shutdown passed |
| Standard manual beside Debian | Current root replacement on separate QA copy, original3 partitions/8 critical hashes retained, graphical Home/baseline passed; original Debian booted through explicit EFI entry |
| Workstation BIOS and UEFI initial entry | Unchanged live boot, offline erase install, installed Home/Work,1207-package baseline and real stock rootless container payload passed |
| Workstation BIOS after restart | NOT accepted: PAM main network preparation failed on two GUI attempts; ordinary TTY works; cause unresolved |
| Workstation UEFI after restart | Same unchanged disk passed a complete ordinary menu Restart, password Home/Work entry, new boot ID, retained files, automatic rootless container payload and menu Shut down exit0; shared password manager visible in both menus |
| Separately upgraded Workstation | Signed APT upgrade/state preservation, independent Home/Work DNS, stock simultaneous VPNs, selected exit TCP/UDP, SSO/PKCE, virtual carrier recovery and rootless VPN nonce passed within their stated scope |
| Sources and signing | Complete image-matched source mappings;3753 readback file hashes; detached local QA signature for both ISO hashes and source archive |

The initial pinned Terminal click sometimes showed no window; this remains
open. Later unchanged UEFI menu-search launches and the complete ordinary
restart/data/rootless/shutdown chain passed. They do not qualify the pinned
click or the failed BIOS post-restart entry.

The manual image8 case reused an existing QA Karyo ESP without formatting and
formatted only its prior Karyo root. The original Debian partitions were not
resized. Fresh disposable firmware was used for this copy, so this is not an
old NVRAM preservation claim. Automatic GRUB neighbor detection, Windows dual
boot, encryption and arbitrary resizing remain unqualified.

Real Secure Boot, physical BIOS/modern hybrid-GPU laptops, Wi-Fi, webcam/audio,
USB/NTFS, lid/suspend/power/external displays and Windows-host VMware clipboard,
file drag/drop and resize require their own observations. Ordinary OVMF and
headless VM success do not qualify those paths. The Windows UI runtime is
currently unavailable; the private roadmap records the concrete tool error.

The independently maintained IDE package remains postponed. No private client
overlay, account enrollment, user profile, admission key or signing secret is
part of these public images. Shared applications are installed once; each
desktop keeps separate state and service/network contexts. No Wine/Darling
compatibility expansion is included in this checkpoint.

The artifact directory includes exact package inventories, resolved binary
input identities, package plans, build manifests and size reports for each ISO.
Build manifests retain their build-time gate status; later observations are
reported here and in the versioned validation receipts, not backdated into them.
Byte-identical independent rebuilds have not been demonstrated.

Consult VALIDATION_STANDARD_IMAGE8.json, VALIDATION_WORKSTATION_IMAGE8.json,
VALIDATION_MANUAL_ALONGSIDE_IMAGE8.json,
VALIDATION_WORKSTATION_NETWORK_IMAGE8.json and
VALIDATION_IMAGE8_SOURCE_PUBLICATION.json for the individual evidence boundaries.


Startup-frame review of the unchanged image8 cohort now covers both editions,
live and installed, under BIOS and UEFI. Every recorded PNG was hash-checked;
region changes selected boundary frames for visual review. The themed GRUB,
Plymouth logo/progress bar, and Home or greeter were visible. No OS console log
was visible in the reviewed post-GRUB boundaries. Firmware/early-loader text
before themed GRUB, GRUB kernel/initramfs loading panels and permitted black
transitions remain visible. Sampling gaps, incomplete pixel-region coverage
and shutdown splash remain explicit limits. See VALIDATION_STARTUP_IMAGE8.json.
This does not change the failed Workstation post-restart login or qualify a
physical display.

An ordinary installed Home theme/accent change also completed automatic native
palette synchronization. The selected theme and its resources were independently
confirmed inside the real initramfs. Its next actual boot and shutdown appearance
remain unqualified after the QA emulator stopped responding during observation.
This is a component synchronization pass, not a selected-palette boot pass. See
VALIDATION_BOOT_PALETTE.json and BOOT_PALETTE.md.

## Remaining acceptance

| Gate | Current boundary |
| --- | --- |
| Workstation BIOS restart entry | Original main-network preparation failure remains unresolved; later diagnostic entries do not qualify the unchanged ISO |
| Pinned application launch | Intermittent missing first window remains unresolved; successful search launches do not replace this check |
| Selected owner palette | Native synchronization and initramfs contents passed; next selected boot and shutdown appearance remain open |
| Hardware and Windows-host integration | Physical devices, Secure Boot and actual host UI events need their own observations |
| External IDE | Deferred pending the independently maintained package |

Further attempts on an unresolved problem require a concrete new observation.
Diagnostic builds retain separate identities and do not replace these image
manifests or establish a fix. The supplied artifacts remain a development QA
checkpoint until the applicable acceptance gates are closed. A new metadata
checkpoint may reuse the exact ISO/source bytes while signing newer documentation;
it must state both the original build inputs and the documentation revision.
