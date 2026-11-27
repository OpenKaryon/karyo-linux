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

- P0: licensed foundation and sanitized ownership inventory exist; full external
  edition input versions and redistribution decisions remain unresolved.
- P1: Builder's native archive/signing mechanism passed genuine signed APT
  install, conffile-preserving upgrade and purge. Final edition dependency
  closure, release key and publication are still separate work.
- P2: genuine hybrid preview ISOs were built and their package, signature and
  firmware-menu evidence recorded. The installer preview reached Home on clean
  BIOS/no-NIC and UEFI boots.
- P3: the unchanged desktop preview containing installer v4 completed fresh
  offline erase-disk installation on BIOS/MBR and UEFI/GPT, with normal unmount
  and native GRUB. Both disks booted without ISO or NIC through password login
  to Home and terminal. Initial-account, sudo, keyboard, resolver, native APT
  planning and absence of live overrides passed. This closes those preview
  gates, not manual partition/alongside/encryption or final-edition acceptance.
- P4: normal Chromium close/relaunch restored tabs. Native GRUB renderers,
  Plymouth parsing/palette/follower lifecycle and installed BIOS and UEFI package
  upgrades/handoffs have scoped evidence. The v5 installer appearance was observed
  separately from the source image. Full transitions, selected owner palette,
  final-image hygiene/defaults and physical display gates remain open.
- P6: saved genuine Standard-base BIOS/MBR and UEFI/GPT installations completed
  signed current-cohort APT upgrade, normal reboot to Home/terminal, independent
  account/desktop/data/conffile preservation checks and normal shutdown. See
  INSTALLED_UPDATES.md. The complete Workstation update remains separate.
- P5/P7: complete editions and the release matrix are not accepted. A draft
  input or source test does not close these gates.

See LIVE_PREVIEW.md, INSTALLER_PREVIEW.md and
VALIDATION_FRESH_DESKTOP_INSTALL.json for exact inputs and observed boundaries.
No boot-menu, container or fixture result substitutes for installing and booting
the resulting ISO.

Real Windows-host clipboard/DnD/display events, Secure Boot and physical laptop
devices are explicit gates. Do not infer them from headless or ordinary OVMF
tests. Standard and Workstation image names must both start with karyo-linux-.
Source/account credentials, test user state and signing private keys never enter
the artifact. Privately added applications require a separately reviewed image
publication boundary and complete inventory.
