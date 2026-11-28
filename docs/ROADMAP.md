# Distribution milestones

This is a development acceptance map, not a production release declaration.
The last complete artifact publication is the final version4 image12 QA
checkpoint. Both exact contents/source maps, independent source readback and
exported-key signature checks passed. Standard12 has separate live and installed
observations below. Workstation12 has its own live observations; offline
installations are running and full installed runtime acceptance remains separate.
QA_REPORT.md and the exact validation receipts distinguish these snapshots.

| Stage | Implemented and observed | Remaining scope |
| --- | --- | --- |
| P0 | GPL-3.0-or-later foundation, ownership/inventory, two explicit edition recipes, external versions/hashes and original notices | Keep final artifacts bound to exact per-component source revisions; the IDE input is explicitly deferred |
| P1 | Native repository/signing/image stages; verified signed APT install/update/purge and dependency plans | Production signing-key trust and an online publication channel are not implied by temporary QA signatures |
| P2 | Both final image12 hybrid ISOs passed exact contents/source checks, actual BIOS/UEFI live Home and enforced live Secure Boot with automatic virtio DHCP/DNS/HTTPS | Complete final Workstation12 installed/runtime paths; real VMware host integration remains open |
| P3 | Both image10 editions and final Standard12 completed fresh offline BIOS/MBR and UEFI/GPT installs, ISO-free password Home/terminal, reboot, retained files and normal shutdown | Final Workstation12 installed observations; automatic adjacent-OS detection, Windows dual boot and encryption are not accepted |
| P4 | Packaged defaults, opaque branded installer, GRUB/Plymouth, finite palettes and ordinary owner-theme observations; browser restoration and user-override evidence | Current-candidate sampled transitions and actual physical device behavior; intermittent startup/panel-launch issues remain explicit |
| P5 | Real Home/Work switching, separate network/resolver objects, stock simultaneous VPN/private DNS/traffic, Work reconnect/exit and rootless payload on scoped image10 paths | Automatic late-carrier/VPN-down DNS recovery on the corrected image; current-image app visibility/launch and full lifecycle; IDE deferred |
| P6 | Signed preset install/removal preserves shared dependencies/data; installed signed updates and reboot preserve accounts/configuration/files | Keep each update receipt attached to its actual previous installation and selected package cohort |
| P7 | Both final image12 ISOs, exact source/notices companion, independent source readback and detached QA signatures | Complete the final Workstation runtime matrix; unavailable hardware/Windows gates remain documented |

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
