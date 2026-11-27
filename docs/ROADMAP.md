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
- P5: Workstation image6 built and passed contents/source inspection, but its
  actual offline cold UEFI live entry failed during runtime activation. The DE
  separates bounded systemd startup waiting from short network commands; a
  corrected whole-image cold graphical run is still required. Forge remains
  explicitly deferred pending its separately maintained Linux package.
- P6: signed Standard-base updates preserved account/profile/data/conffile state
  across normal reboot on both firmware modes. A separate actual Workstation
  installation also completed signed APT upgrade and normal reboot, retained
  both accounts and data, and showed Home/Work menus and terminal operation.
  Both real sessions resolved a public hostname from distinct namespaces.
  Active VPN/authentication/carrier-transition behavior on the final installed
  Workstation is not established by that baseline.
- P7: final corrected editions, complete firmware/install/update matrix and
  source/notices/checksum/signature publication remain open. Both intermediate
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
