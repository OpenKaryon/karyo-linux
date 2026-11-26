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

Current state: P0 inventory and draft documents only. No repository or image
stage is accepted by these files. Each stage updates its status with actual
input identities and observed results. A fixture pass does not substitute for
installing and booting the resulting ISO.

Real Windows-host clipboard/DnD/display events, Secure Boot and physical laptop
devices are explicit gates. Do not infer them from headless or ordinary OVMF
tests. Standard and Workstation image names must both start with karyo-linux-.
Source/account credentials, test user state and signing private keys never enter
the artifact. Privately added applications require a separately reviewed image
publication boundary and complete inventory.
