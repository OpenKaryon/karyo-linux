# Distribution milestones

> Archived integration notes: third-party names and identifiers have been
> anonymized. These placeholders are not installable package names, commands
> or a supported adapter contract. Current generic integration uses private
> NetworkManager and registered desktop workers.


This is a development acceptance map, not a production release declaration.
The table retains the complete version4 image12 QA matrix and its exact source,
signature, firmware and installed-session receipts. The later local
0.1.0-dev.20261129.1 artifact pair stays unchanged; selected Standard live and
installed preparation observations are recorded separately below. Current
edition recipes select the next 0.1.0-dev.20261129.2 candidate, which has not yet
been built or accepted. Recipe selection does not relabel any previous evidence.

| Stage | Implemented and observed | Remaining scope |
| --- | --- | --- |
| P0 | GPL-3.0-or-later foundation, ownership/inventory, two explicit edition recipes, external versions/hashes and original notices | Keep final artifacts bound to exact per-component source revisions; the IDE input is explicitly deferred |
| P1 | Native repository/signing/image stages; verified signed APT install/update/purge and dependency plans | Production signing-key trust and an online publication channel are not implied by temporary QA signatures |
| P2 | Both final image12 hybrid ISOs passed exact contents/source checks and actual BIOS/UEFI live Home; enforced live Secure Boot and automatic virtio DHCP/DNS/HTTPS on UEFI | Real VMware host integration remains an external gate |
| P3 | Both final editions completed fresh offline BIOS/MBR and UEFI/GPT installs, ISO-free password Home/Terminal, one reboot, retained files and normal shutdown per disk; earlier copied-disk manual cases remain separately bound | Automatic adjacent-OS detection, Windows dual boot and encryption are not accepted |
| P4 | Packaged defaults, opaque branded installer, GRUB/Plymouth, compact 640x480 help, finite palettes, owner-theme and browser user-choice observations | Long shared-TCG live handoff and intermittent panel/startup issues remain; physical devices require their own evidence |
| P5 | Final Workstation Home/Work, both Bitwarden empty forms, external_provider first setup, kubectl/rootless and stock WireGuard/OpenVPN/external_provider; separate DNS/traffic, disconnect/reconnect, Work exit, late carrier/cycle and saved-client reboot observations | Physical network roaming, unsampled instants and broader provider/account scenarios remain separate; IDE explicitly deferred |
| P6 | Signed preset install/removal preserves shared dependencies/data; installed signed updates and reboot preserve accounts/configuration/files | Keep each update receipt attached to its actual previous installation and selected package cohort |
| P7 | Both final image12 ISOs, exact source/notices companion, independent source readback, detached QA signatures and complete stated VM matrix | Final local delivery inventory/export checks are a separate handoff operation; unavailable hardware/Windows gates remain documented |

## Current installed and network evidence

VALIDATION_STANDARD_IMAGE10.json and VALIDATION_WORKSTATION_IMAGE10.json
record the actual firmware/platform package, account/defaults, reboot/data,
normal shutdown and independent partition-header observations. Current installed
Standard Secure Boot used fresh stock Microsoft variables, the stock signed
fallback and actual SecureBoot/SetupMode/lockdown state. It does not establish
live or Workstation Secure Boot, another ISO or physical firmware support.

VALIDATION_WORKSTATION_NETWORK_IMAGE10.json retains successful ordinary
browser SSO/PKCE, simultaneous Home WireGuard and Work external_provider, private DNS,
digest-checked TCP/UDP, bounded reconnect continuity and rootless network payload.
The subsequent Home disconnect restored its route but lost public DNS. The
controlled QA-only correction and selected Work exit evidence have explicit
prerequisites; they are not an automatic image fix. The QA USB link also required
explicit DHCP selection, so ordinary automatic physical DHCP remains a gate.

The source fix has native Debian and Ubuntu evidence and a coherent package
cohort. VALIDATION_IMAGE11_PREPARATION.json binds its new signed repositories
and firmware dependency plans. VALIDATION_PROFILE_UPDATE11.json records actual
signed updates on read-only-backed copies of genuine Standard BIOS and
Workstation UEFI installations: only expected profiles changed, original data
survived normal reboot, and ordinary Home/Work retained-file reads used distinct
network/resolver objects. That no-NIC update is not connectivity or fresh-ISO
acceptance. No older passing observation is reassigned to image11.

[VALIDATION_LIVE_BOOT11.json](VALIDATION_LIVE_BOOT11.json) adds exact Standard11
live BIOS and enforced Secure Boot observations. Its ordinary virtio NIC obtained
DHCP automatically, with public DNS and HTTPS from the live main desktop; this
does not qualify physical Wi-Fi or hotplug. A separate diagnostic exposed the
signed EFI loader's font restriction and a visible BIOS fallback warning.
The next recipe selects the font by platform and names the live desktop Home.
These source follow-ups target version 0.1.0-dev.20261128.4 and now have separate
Standard12 live and installed evidence below. Workstation12 remains pending.
Original image11 artifacts are unchanged.

[VALIDATION_STANDARD11_BIOS_INSTALL.json](VALIDATION_STANDARD11_BIOS_INSTALL.json)
records the fresh Standard11 no-NIC BIOS installation, ISO-free Home/Terminal,
ordinary reboot, retained file, independent MBR readback and unprovisioned
Bitwarden startup. Its normal shutdown passed. UEFI, Workstation, network
lifecycle and the next-recipe changes remain separate gates.

## Other scoped evidence

- MIGRATION_INVENTORY.md identifies ownership and the launcher matrix. Shared
  applications are installed once, with per-desktop state/services. No account,
  organization endpoint, private overlay or enrollment belongs in public inputs.
- VALIDATION_PRESET_LIFECYCLE.json covers native signed preset transactions,
  shared dependencies, retained user data and ordinary CPU scientific tools;
  it is not an image or GPU/ML benchmark.
- VALIDATION_BROWSER_DEFAULTS.json and VALIDATION_BOOT_PALETTE.json retain
  exact component and ordinary GUI observations. Final firmware/display behavior
  remains scoped to the image and sampled frames that were actually observed.
- VALIDATION_MANUAL_ALONGSIDE_IMAGE8.json covers manual free-space installation
  beside preserved Debian on a separate copied disk: retained partition/file
  identities and both OS entries were observed. It does not establish resizing,
  old NVRAM preservation, automatic neighboring GRUB entries or Windows support.
- Historical failed observers, startup cases and narrower passing checkpoints
  remain in their receipts and QA_REPORT_IMAGE8.md. Later success does not erase
  an intermittent main-profile preparation or first pinned-window launch issue.

## Final recipe Standard live checkpoint

[VALIDATION_STANDARD12_LIVE.json](VALIDATION_STANDARD12_LIVE.json) binds the
unchanged version4 Standard ISO to exact offline contents/source checks and
actual BIOS/UEFI Home, first Start-menu Terminal and opaque installer entry.
Both firmware modes now show the themed menu; the earlier font error was not
seen in the reviewed samples. UEFI additionally has actual SecureBoot1,
SetupMode0/integrity and automatic virtio DHCP with Home DNS/HTTPS, without
manual repair. These observations do not qualify an installed target or Workstation.

Both shared TCG runs have a long black interval between splash and Home; seamless
handoff remains open. BIOS menu help also clips at the observed640x480 resolution.
Keep these limits alongside the firmware text and sampled-frame boundaries;
successful live entry does not erase them or qualify physical performance.

## Final Workstation live checkpoint

[Workstation live evidence](VALIDATION_WORKSTATION12_LIVE.json) separately records
its unchanged final ISO, real BIOS/UEFI Home and first dock Terminal, Home/Work
listing and opaque branded installer entry. UEFI SecureBoot1/SetupMode0/integrity
and ordinary automatic virtio DHCP/DNS/HTTPS passed without repair. Both live
captures retain the long black splash-to-Home interval; installation and full
Home/Work network lifecycle still require their own observations.

## Final Standard offline installed checkpoint

The [final artifact receipt](VALIDATION_IMAGE12_ARTIFACTS.json) binds both ISOs
to their exact source companion, 3775 independent decompressed file hashes and
detached QA signature verification with an exported public key and no secret key.
Recipe revision and binary-repository producer are deliberately separate. This
is a local QA artifact set and does not establish production signing trust or
Workstation runtime success.

[BIOS](VALIDATION_STANDARD12_BIOS_INSTALL.json) and
[UEFI](VALIDATION_STANDARD12_UEFI_INSTALL.json) now bind the unchanged version4
Standard ISO to fresh offline installations, ISO-free password Home login and
dock Terminal, 1175 exact package identities, one ordinary reboot, unchanged
user-file readback and normal shutdown. Read-only disk headers confirm MBR and
GPT respectively. No target package or bootloader repair was used.

UEFI preserves the actual installer-produced firmware variables. BootCurrent
selects the registered Karyo entry and its signed shim first stage. SecureBoot1,
SetupMode0 and integrity lockdown were observed before and after reboot; this
is not an unverified fallback or a firmware reset that hides the installed entry.

The BIOS empty-desktop sample contains seven readings over 31.6 seconds, with
474.7 MiB median used memory by MemAvailable in the 3 GiB TCG guest. Its name-only
process filter conservatively flagged Files; the raw false flag is retained.
The native command line confirms the ordinary windowless Files DBus service,
and the actual empty desktop frame was reviewed. This whole-guest measurement
includes normal services and caches and is not a physical or minimum-RAM claim.

Installed networking, final Workstation runtime, source/signature publication
and physical/Windows-host gates remain separate. The earlier long live black
handoff and 640x480 menu-help clipping remain open appearance issues.

## Required final boundaries

Both filenames must start with karyo-linux-. Publish inventories, resolved inputs,
source/notice mappings, SHA256SUMS/signature, installation/update instructions,
QA report and known limits beside the exact artifact set. Preserve upstream
licenses and distinguish captured source provenance from bit-identical rebuilds.

BIOS/UEFI, actual enforced Secure Boot, real Windows-to-VMware clipboard/DnD/
resize, and physical Wi-Fi/camera/microphone/USB/NTFS/audio/brightness/lid/suspend/
power/external-display behavior have separate acceptance scopes. The unavailable
Windows UI runtime and physical devices cannot be replaced by headless QMP or
source tests. Temporary QA signing is not production publisher trust.

Wine/Darling inputs remain frozen and their compatibility limits are retained.
The independently maintained IDE artifact is deferred by the user. These limits
do not authorize placeholder applications, copied credentials or a successful
label on an unobserved release gate.


## Final installed stock VPN checkpoint

[Current Workstation network evidence](VALIDATION_WORKSTATION_NETWORK_IMAGE12.json)
records the unchanged installed UEFI image with stock Home WireGuard/OpenVPN and
Work external_provider. Separate DNS, TCP/UDP nonces, Work rootless traffic and selected-exit
traffic passed. Ordinary disconnect/reconnect and public DNS restoration passed
without the earlier QA-only DNS repair. Finite watches retain exact timing
limits; they do not establish continuous success at unobserved instants.

Keep carrier-cycle, UEFI reboot/data/shutdown, physical/Windows-host and production
publisher trust gates separate. No client forks, copied accounts or target
package repair were used for these final-image observations.


## Final Workstation UEFI completion

[The installed follow-up](VALIDATION_WORKSTATION12_UEFI_REBOOT.json) separately
records the final UEFI disk's automatic recovery after one virtual carrier
cycle, normal reboot, retained files/rootless data, saved-client traffic and
enforced Secure Boot through its original registered shim entry. Normal
shutdown and independent read-only GPT observation completed without a target
repair or second installation. The observer's initial no-tunnel expectation
and the known pointer/pinned-window limits are retained explicitly.

All current-image VM claims keep their original hashes and scopes. These
development observations do not declare a production channel or qualify
unavailable physical hardware and real Windows-host integration.

## Next grouped-inventory candidate

Both edition recipes now select 0.1.0-dev.20261129.2 with the coherent profile
package closure: shared accounts 0.1.3-6, host 0.1.3-7 and runtime 0.1.3-9,
plus their exact related component versions. Standard changes eight selected
pins; Workstation additionally changes the existing upstream-client launcher
component. No package is added to either edition by this pin update.

The shared-module producer and the two restart-policy package producers retain
their actual source revisions. Native Debian installed inventory updates and
fresh Ubuntu package-owned needrestart deferral have separate observations in
Builder's service-inventory receipt. The Ubuntu check preserved controller,
physical helper and networkd identities during ordinary APT, then reached Home
through installed LightDM/PAM after explicit maintenance. It did not exercise
live-family VPN traffic during the transaction.

This input selection is not a new image acceptance. Next prepare exact signed
archive dependency plans and source mappings before rebuilding the changed
media. Preserve both previous signed cohorts and avoid repeating the closed
full VPN/install matrix. The remaining long display handoff, original
intermittent launch failure and external hardware/Windows gates stay open.
