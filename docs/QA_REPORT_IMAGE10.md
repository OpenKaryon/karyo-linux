# Image10 development QA checkpoint

> Archived integration notes: third-party names and identifiers have been
> anonymized. These placeholders are not installable package names, commands
> or a supported adapter contract. Current generic integration uses private
> NetworkManager and registered desktop workers.


This is local development acceptance, not a production release or channel.
The current images are version 0.1.0-dev.20261128.2. The prior image8 report is
retained unchanged in QA_REPORT_IMAGE8.md; its results are not reassigned to
these images. Read the individual receipts for exact actors and limits.

## Current artifacts

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| karyo-linux-0.1.0-dev.20261128.2-amd64.iso | 2103255040 | 93196f000bb2b0096dbdda1be521a098d3ce8bf214920fc5d511946f5b916e8d |
| karyo-linux-workstation-0.1.0-dev.20261128.2-amd64.iso | 2634518528 | 23ae5aa5b1a0213ad41471fa08eaa00ed5770a0518ba843afda034d9cd7f5b32 |
| karyo-linux-0.1.0-dev.20261128.2-sources.tar.zst | 5362118940 | c6c87a1480fa4743154887838eeb60fb39cffc37a91c78c4e95acc84cda3fe65 |

The detached QA signature covers both ISO hashes and the source archive. Its
public fingerprint is 46501CCF60FE4A99DD5080A68BB95B601EB19146. Verification
also passed with the exported public key in a separate empty GPG home containing
no private key. Establish the QA fingerprint separately; this temporary identity
does not establish production publisher trust. No public publication is implied.

## Observed matrix

| Path | Current observation |
| --- | --- |
| Standard static inspection | 1174 installed plus 13 archive-only shipped binary controls, exact requested versions, signed offline archive, cleanup and complete sources passed |
| Standard BIOS and ordinary UEFI | Fresh no-NIC offline Calamares10 installs, actual platform job, ISO-free password Home/Terminal,1175-package baseline, normal reboot, retained user file and ACPI shutdown passed |
| Actual Standard partition tables | Read-only logical sectors of the shut-down QA disks independently confirmed BIOS MBR and UEFI GPT |
| Standard installed Secure Boot | Fresh stock Microsoft OVMF variables, stock signed fallback, actual SecureBoot1/SetupMode0/integrity, ordinary Home/Terminal, retained file and normal shutdown passed without target repair |
| Selected Standard owner palette | Ordinary Dark/Moss Settings choice, naturally scheduled native initramfs confirmation and selected shutdown/startup splash observed in bounded one-second samples |
| Workstation static inspection | 1214 installed plus 11 archive-only controls, exact versions, signed archive, cleanup and689 Debian source identities with no unresolved mapping passed |
| Workstation live BIOS and UEFI | Both current no-NIC boots reached Home, ordinary Terminal and Home/Work listing; opaque branded installer opened without live package repair |
| Fresh Workstation installation | Both genuine offline installs completed; ISO-free password Home, Work switching/Terminal,1215-package baseline, distinct network/DNS contexts, normal reboot/reentry, retained files, actual rootless container payload, ordinary shutdown and independent MBR/GPT readback passed; complete network lifecycle remains open |
| Installed updates | Separate earlier accepted Standard9 and Workstation8 disks updated to installer10 through signed APT without reinstall; scoped reboot/state/data preservation and shutdown passed |
| Source companion | Both exact current maps, archive-only packages, retained signed metadata/notices and3771 independent decompressed file hashes passed |

The signed local artifact set is a QA checkpoint. Static source/signature success
does not qualify an installation, a GUI session or a VPN lifecycle. Build-time
gate fields remain the original build observations; later evidence is recorded
in versioned receipts rather than backdated into build manifests.

See VALIDATION_STANDARD_IMAGE10.json, VALIDATION_WORKSTATION_IMAGE10.json,
VALIDATION_IMAGE10_SOURCE_PUBLICATION.json, VALIDATION_STANDARD_UPDATE10.json,
VALIDATION_WORKSTATION_UPDATE10.json and VALIDATION_BOOT_PALETTE.json.

## Current installed Workstation network follow-up

The unchanged current UEFI image completed ordinary browser SSO/PKCE for stock
external_provider, private Work DNS and digest-checked TCP/UDP, including cached rootless
container HTTP by numeric address and private DNS name. Home simultaneously used
stock NetworkManager WireGuard with its own DNS and full default route. All 24
Home continuity observations passed across 309.834 seconds, enclosing ordinary
Work disconnect and reconnect without reauthentication or daemon restart. The
captured network/resolver objects stayed distinct; the physical host had no
tunnel interface. Only disposable accounts/endpoints were used. See
VALIDATION_WORKSTATION_NETWORK_IMAGE10.json for exact image/revision and limits.

The subsequent Home WireGuard disconnect restored the ordinary route but lost
public DNS. Its original failure is retained; no service restart or manual DNS
repair is counted as acceptance. The generated NM base connection had started
without DNS while the QA machine was offline. Synchronizing it after late
physical attachment needs investigation. This prevents full lifecycle acceptance
and does not invalidate the earlier bounded simultaneous-traffic observations.
The own QA USB link also required explicit stock DHCP selection before baseline;
this physical-input setup is distinct from a DE or package repair.

The following controlled QA-only correction populated the generated Home NM
base with the already captured physical DNS and used native device reapply.
Public DNS/HTTPS recovered without restarting services. This supports the cause
above but is not an automatic product fix. With that prerequisite explicit,
ordinary Work exit selection passed external TCP/UDP nonce/source verification,
private DNS, public HTTPS and rootless HTTP; Home retained its ordinary route,
DNS and HTTPS. Native deselection preserved Work traffic. Only the owned route
was removed and the routing peer's original forwarding value was restored.

## Remaining acceptance and known boundaries

- Current Workstation BIOS and UEFI disks completed normal ACPI shutdown,
  exit0/OOMfalse, with independent read-only MBR/GPT sector verification.
  Finish automatic Home DNS restoration after WireGuard disconnect and virtual
  carrier recovery. Selected-exit evidence and its QA-only Home prerequisite are
  recorded above, alongside current-image SSO, simultaneous private VPN/DNS,
  rootless network payload and ordinary Work reconnect. Earlier upgraded-image
  observations remain separate and do not complete that matrix.
- The earlier Workstation BIOS main-network preparation failure after restart
  is unresolved. Current initial live entry does not demonstrate its repair.
  Intermittent first pinned-window launch is also separate from observed
  successful ordinary menu-search launches.
- Current Secure Boot evidence covers installed Standard only. Live/Workstation
  Secure Boot, physical firmware and modern hybrid graphics require separate
  observations. Ordinary OVMF does not demonstrate enforcement.
- The selected palette samples show the chosen logo/progress on real shutdown
  and startup of the QA guest. They cannot exclude shorter console flashes or
  qualify physical displays and another edition's selected appearance. The
  earlier image8 observer failure remains historical, not relabelled as success.
- The older accepted manual replacement beside preserved Debian used its own
  copied QA disk and firmware. It does not establish current-image automatic
  neighbor detection, Windows dual boot, resizing or encryption support.
- Physical Wi-Fi, camera/microphone, USB/NTFS, sound, brightness, lid/suspend,
  power and external displays remain hardware gates. The official Windows UI
  runtime still fails during initialization, so actual host clipboard/DnD/resize
  remains unobserved; headless QMP and Linux-only tests do not replace it.
- The separately maintained IDE package remains explicitly deferred. No private
  overlay, personal account, user enrollment or signing secret is included.
  Shared applications are installed once with per-desktop state and services.

Original upstream licenses, external source-view limits and lack of demonstrated
bit-identical independent rebuilds remain explicit. Wine/Darling inputs are
frozen; this checkpoint expands no engine or application compatibility claim.
