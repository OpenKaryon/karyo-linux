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
- P3: own Calamares configuration, launcher, target policy and genuine packages
  exist. A first offline BIOS pass reached grub-install and exposed missing
  target virtual mounts, now configured. Manual diagnostic repair booted the
  copied disk to normal Home without ISO or NIC; this does not close the full
  Calamares install gate. Corrected UEFI installation is in progress.
- P4: browser defaults have bounded native package/policy evidence. Native
  Plymouth X11 and actual BIOS/UEFI GRUB theme renderers accepted the artwork.
  Full boot transitions, owner palette and final system defaults remain open.
- P5-P7: complete editions and the release matrix are not accepted. A draft
  input or source test does not close these gates.

See LIVE_PREVIEW.md and INSTALLER_PREVIEW.md for observed failure boundaries.
No boot-menu, container or fixture result substitutes for installing and booting
the resulting ISO.

Real Windows-host clipboard/DnD/display events, Secure Boot and physical laptop
devices are explicit gates. Do not infer them from headless or ordinary OVMF
tests. Standard and Workstation image names must both start with karyo-linux-.
Source/account credentials, test user state and signing private keys never enter
the artifact. Privately added applications require a separately reviewed image
publication boundary and complete inventory.
