# Distribution milestones

| Stage | Deliverable | Completion evidence |
| --- | --- | --- |
| P0 | Inventory, ownership, licensed repository and draft edition plans | Public inputs contain no organization configuration; draft status explicit |
| P1 | Builder APT repository stage | Exact package input checks; signed repository install/upgrade on clean Debian |
| P2 | Builder minimal Standard live image | Same documented path produces BIOS/UEFI bootable hybrid ISO |
| P3 | Offline Calamares installation | BIOS/MBR and UEFI/GPT installed boot with ISO removed; real owner and APT |
| P4 | Distribution defaults and boot appearance | Actual live/installed sessions; retained user choices; normal boot/shutdown |
| P5 | Workstation recipe and Home/Work layout | Shared payloads, own service/DNS contexts, real simultaneous VPN and reboot |
| P6 | Presets and installed upgrade | Planned package changes, preserved user data and two-version upgrade |
| P7 | Release matrix and artifacts | Both editions, manifests/checksums/signing, documented actual device limits |

Current observed state:

- P0/P1: the licensed public foundation, explicit original external inputs and
  signed APT stages exist. Exact-input install/upgrade/purge and both edition
  dependency plans have native evidence. Public release-key/channel publication
  is separate from the temporary QA signing identity.
- P2/P3: Standard image6 built, passed package/signature/source inspection and
  reached Home on actual no-NIC BIOS and UEFI live boots. Installer8 completed
  genuine offline BIOS/MBR and UEFI/GPT erase-disk installations. Both installed
  disks reached ordinary password login, Home and terminal without ISO or NIC;
  installed account/defaults/live-payload checks passed. BIOS normal reboot and
  shutdown have separate evidence. See VALIDATION_STANDARD_IMAGE6.json.
- P2 latest cohort: Standard image8 passed exact contents/source/signature
  inspection and both fresh no-NIC BIOS/UEFI boots reached Home, terminal and the
  opaque installer without live package repair. Both new offline Calamares8
  erase-disk installations completed, including native bootloader and unmount;
  each live VM shut down normally. Both same disks then booted without ISO
  or NIC through ordinary password login to Home and terminal. Installed package,
  account, live-removal and defaults checks passed. Normal menu Restart returned
  to Home with a changed boot ID and retained user file; menu Shut down exited0
  on both firmware modes.
  See VALIDATION_STANDARD_IMAGE8.json.
- P3 manual case: installation into free space beside an existing Debian root
  completed with a new ESP/root and retained all original partition identities
  and selected critical file hashes. Both OS kernels booted from their own roots;
  original Debian login and shutdown passed. Karyo's first graphical login
  failed, and automatic neighboring GRUB detection was absent. This is a bounded
  preservation/manual-layout observation, not accepted graphical dual boot.
  See VALIDATION_MANUAL_ALONGSIDE_IMAGE6.json.
- P4: opaque installer8 identity/appearance and real progress/finish were
  observed in Standard6. Browser restoration, finite boot palettes and the
  installed palette follower/handoff have scoped component evidence. Final
  image transitions and physical display behavior remain separate.
- P5: the corrected Workstation image8 passed exact contents/source inspection
  and both actual cold no-NIC BIOS/UEFI boots reached ordinary Home and terminal.
  The stock desktop CLI listed Home and Work; the opaque themed installer opened
  without live repair. Both actual offline installs and ISO-free initial password Home/Work sessions
  passed installed baseline and stock rootless container payload checks. The
  normal BIOS restart reached greeter but two post-reboot GUI entries failed at
  main network preparation; ordinary TTY login works. The unchanged UEFI disk
  later passed one complete ordinary menu Restart, password Home/Work entry,
  retained data, automatic rootless container payload and menu Shut down exit0.
  The unresolved BIOS path still prevents complete Workstation acceptance.
  See VALIDATION_WORKSTATION_IMAGE8.json. Forge remains explicitly deferred
  pending its separately maintained Linux package.
- P6: signed Standard-base updates preserved account/profile/data/conffile state
  across normal reboot on both firmware modes. A separate actual Workstation
  installation also completed signed APT upgrade and normal reboot, retained
  both accounts and data, and showed Home/Work menus and terminal operation.
  Both real sessions resolved a public hostname from distinct namespaces.
  A later ordinary-user check on the upgraded installation completed stock
  VPN enrollment, private peer DNS and real TCP/UDP nonce exchanges in Work,
  while Home retained public DNS/HTTPS in a separate network and resolver.
  Detailed endpoint and realm observations remain outside public Git.
  A subsequent ordinary Home WireGuard and Work external_provider run also passed real
  private DNS/TCP/UDP and separate default routing. Work down/up completed
  during180.61 seconds of Home traffic:172 successful probes and zero errors.
  Disabling the fixture restored Home ordinary routes, public DNS and HTTPS.
  This is a private-payload/default-route fixture, not public forwarding through
  the QA WireGuard endpoint. A separate ordinary Work exit-node selection also
  passed real IPv4 TCP/UDP forwarding to an external endpoint, with direct Home
  egress retained and direct Work routing restored after deselection. This does
  not claim distinct geographical public IPs. Stock browser SSO/PKCE and a single virtual carrier down/up subsequently passed
  on that upgraded system. A real rootless Docker HTTP nonce passed through Work
  VPN by numeric and private DNS names; Home retained its own network. Physical
  carrier behavior and fresh Workstation reboot recovery remain separate. See
  VALIDATION_WORKSTATION_NETWORK_IMAGE8.json.
- P7: both corrected image8 artifacts and their image-matched source/notices
  archive are built and hash-checked. The archive passed independent sequential
  readback; detached QA signatures cover both ISO hashes and the source archive.
  Complete firmware/install/update acceptance and production channel publication
  remain open. See VALIDATION_IMAGE8_SOURCE_PUBLICATION.json. Both intermediate
  installed-set source maps are complete and their exact original Debian source
  archives are cached and hash-checked; preparation is not release publication.

See the exact validation receipts and INSTALLATION.md for observed boundaries.
No boot-menu, container, source test or older successful installation substitutes
for testing the newly selected ISO.

Real Windows-host clipboard/DnD/display events, Secure Boot and physical laptop
devices are explicit gates. Do not infer them from headless or ordinary OVMF
tests. Standard and Workstation image names must both start with karyo-linux-.
Source/account credentials, test user state and signing private keys never enter
the artifact. Privately added applications require a separately reviewed image
publication boundary and complete inventory.

The current Standard image8 manual replacement beside preserved Debian also
passed ordinary ISO-free graphical Home/terminal entry and its1167-package
baseline. All three original partition identities/geometries and eight critical
file hashes matched; original Debian boot and retained SSH identity passed
through explicit one-time EFI selection. This new test used a separate full QA
copy and fresh disposable firmware; it does not claim old NVRAM preservation,
automatic neighboring GRUB entries or Windows support. See
VALIDATION_MANUAL_ALONGSIDE_IMAGE8.json.


Current image8 startup recordings have also been inspected for both editions,
live and installed, with BIOS and UEFI. Hash-checked sampled frames and visual
boundary review show themed GRUB, Plymouth and Home/greeter without an OS
console log in those reviewed post-GRUB boundaries. This scoped observation
does not cover shutdown splash, real owner-palette changes, unsampled flashes,
physical displays or the still-open Workstation post-restart entry. See
VALIDATION_STARTUP_IMAGE8.json.


Standard image9 adds an actual installed Secure Boot fallback observation.
Its1173-package contents and exact source references passed, as did new no-NIC
BIOS/MBR and UEFI/GPT offline Calamares9 installs and ISO-free password entry to
Home/terminal with installed baselines. After a stock same-version shim/GRUB
reinstall, a fresh-MS-variable OVMF boot reached Home/terminal with SecureBoot1,
SetupMode0 and integrity lockdown; the ordinary Home note survived. These facts
do not qualify physical firmware, current live/Workstation Secure Boot, a new
GRUB-version upgrade, or the still-open platform-package maintenance policy.
See VALIDATION_STANDARD_IMAGE9.json for exact inputs and remaining gates.


Workstation image9 is also built and transferred with exact SHA256 verification.
Its 1213 package identities, complete signed installation archive, requested pins,
empty ordinary APT caches/indexes and absence of build accounts/signing state
passed offline inspection. All binaries mapped to exact source inputs with no
unresolved record (688 Debian source identities). This is not cold Workstation
live/install/reboot acceptance. The subsequent installer10 maintenance job is
not part of image9. See VALIDATION_WORKSTATION_IMAGE9.json.


## Current image10 checkpoint

The matching image10 source companion and detached QA signatures are complete
for both exact ISO hashes, including archive-only source controls. Fresh
Standard installer10 BIOS/UEFI, actual partition tables, ordinary reboot/data,
selected owner palette and a separate installed Secure Boot fallback now have
current-image evidence. Workstation static/source and live Home/Terminal/listing
checks passed. Both fresh offline installations, initial ISO-free Home/Work
and actual rootless payload passed. Both normal reboots, password Home/Work
reentry and retained data also passed; shutdown remains pending. P5/P7 final
Workstation runtime acceptance remains pending. QA_REPORT.md is the current
matrix; QA_REPORT_IMAGE8.md preserves the older checkpoint without reassignment.
