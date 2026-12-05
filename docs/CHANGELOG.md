# Development change notes

> Archived integration notes: third-party names and identifiers have been
> anonymized. These placeholders are not installable package names, commands
> or a supported adapter contract. Current generic integration uses private
> NetworkManager and registered desktop workers.


These notes describe the current implementation, not an accepted release. The
final Standard/Workstation virtual matrix has scoped observations; external
gates and known limits remain explicit. Consult QA_REPORT.md and the resolved
manifests for exact delivered versions and source provenance.

## Final recipe candidate: 0.1.0-dev.20261128.4

- Keep the signed image11 binary inputs unchanged. Select the GRUB font by
  firmware: the signed EFI loader's bundled font for EFI, the medium's font
  directly for BIOS. Avoid the earlier preliminary failed BIOS font lookup.
- Name the live desktop Home through the ordinary live-config full-name input.
  The live username remains user; this is not a preprovisioned installed account.
- Capture recipe source separately from the unchanged binary/repository
  producer revisions. Preserve the original UI and profile source bindings in
  the source companion; a new image recipe does not rebuild every binary.
- Build and inspect both editions through the same Builder. Verify the matched
  source companion, independent archive readback and exported-key QA signatures;
  record exact inputs in VALIDATION_IMAGE12_ARTIFACTS.json.
- Observe both final BIOS/UEFI live Home and ordinary Terminal, opaque branded
  installer, and, on each UEFI case, enforced live Secure Boot and automatic
  virtio DHCP/DNS/HTTPS.
  Standard also passed fresh offline BIOS and installer-entry UEFI installation,
  password Home, ordinary reboot and retained file. Workstation passed both
  offline installs, initial Home/Work/rootless and automatic late-carrier
  DNS/HTTPS. BIOS also completed reboot/data/rootless reentry and shutdown.
  UEFI stock WireGuard/OpenVPN and Work external_provider now passed separate DNS,
  nonce traffic, disconnect/reconnect, automatic public DNS restoration and
  selected-exit checks without target repair. See
  VALIDATION_WORKSTATION_NETWORK_IMAGE12.json for sampling boundaries.
  UEFI subsequently passed one virtual carrier cycle, ordinary reboot,
  Home/Work retained data, cached rootless payload, saved-client recovery,
  enforced Secure Boot through the same installed entry and normal shutdown.
  See VALIDATION_WORKSTATION12_UEFI_REBOOT.json; initial observations retain
  VALIDATION_WORKSTATION12_INITIAL_INSTALL.json.
- Retain long black live splash handoffs, low-resolution menu-help clipping and
  sampled/physical boundaries explicitly. Preserve the old report unchanged in
  QA_REPORT_IMAGE10.md; the current QA_REPORT.md distinguishes actual snapshots.

## Image11 intermediate checkpoint: 0.1.0-dev.20261128.3

- Advance the exact profile package cohort for cold NetworkManager DNS
  persistence and select `0.1.0-dev.20261128.3` for both image11 recipes.
- Verify nine Debian DEBs, seven selected functional CTest targets and the
  actual packaged Python modules. Native source recovery passed on Debian and
  Ubuntu separately. These input checks do not establish a new ISO or upgrade;
  the original image10 teardown failure remains recorded.
- Retain installer revision10 and all external engine inputs. Complete exact
  contents/source inspection of both built ISOs, an image-matched source
  companion, independent archive readback and detached QA-signature verification.
  See VALIDATION_IMAGE11_ARTIFACTS.json for the hashes and original source roles.
- Observe actual Standard BIOS and enforced live Secure Boot entry, automatic
  virtio DHCP and Home DNS/HTTPS. Preserve the original font/menu and live-label
  follow-ups rather than treating the source fix above as a passing image test.
- Complete fresh offline Standard BIOS/MBR and UEFI/GPT installations. Both
  installed disks pass password Home/Terminal entry, exact package/module checks,
  ordinary reboot, unchanged user data and normal shutdown. Actual installed
  UEFI SecureBoot1/SetupMode0/integrity persists after reboot with stock signed
  fallback payloads and no target repair or custom keys.
- Keep Workstation11 runtime unqualified. Its offline artifact checks do not
  replace the required final Workstation Home/Work and VPN/DNS lifecycle tests.
  These intermediate results do not qualify recipe version4.

## Image10 QA checkpoint

- Observe real browser SSO, independent stock Home WireGuard/Work external_provider,
  private DNS, TCP/UDP and rootless network payload on the exact installed UEFI
  image. Pass24 Home continuity observations across309.834 seconds around Work
  disconnect/reconnect. Retain the subsequent failed Home DNS restoration after
  WireGuard disconnect as an open lifecycle defect; no full acceptance claim.

- Select native GRUB maintenance packages per installed firmware through the
  common installer10 target job and retain the signed offline package archive.
- Complete fresh offline Standard BIOS/UEFI installs, actual partition-table
  readback, ordinary installed reboot/data/shutdown and stock-enabled installed
  Secure Boot fallback without a target repair.
- Observe automatic owner Dark/Moss synchronization and sampled selected
  shutdown/startup splash on the current installed Standard target.
- Complete exact source correspondence and independent archive/signature
  verification for both current ISO hashes. Include archive-only binaries.
- Pass current Workstation no-NIC live Home/Terminal/listing and opaque installer
  startup, complete both genuine offline installs and initial ISO-free
  Home/Work/rootless payload. Pass one ordinary reboot, Home/Work reentry,
  retained files, cached rootless payload, normal shutdown and independent
  partition-header readback on both firmware modes. Keep the recorded DNS
  teardown defect and final lifecycle gate open. See QA_REPORT.md for exact scope.

## Current image8 QA checkpoint

- Build Standard and Workstation0.1.0-dev.20261127.3 from captured public inputs;
  inspect1167/1207 package identities and complete666/683 Debian source mappings.
- Pass Standard BIOS/UEFI offline install, normal installed login/reboot/shutdown
  and retained data; pass current manual replacement beside preserved Debian,
  including graphical Home and the separately booted original system.
- Pass Workstation initial BIOS/UEFI install, Home/Work and stock rootless
  container payload. Keep BIOS post-reboot PAM network preparation failure and
  incomplete post-reboot Work application recovery explicit; do not label this
  image a fully accepted release.
- Observe browser SSO/PKCE, virtual carrier recovery and actual rootless container
  traffic through Work VPN on a separately upgraded installed cohort.
- Supply an image-matched source/notices archive, independently verify3753 file
  hashes by sequential readback and sign the local QA artifact checksums.

## Latest scoped source-image checks

- Standard image6 is below 2GiB, with 1167 installed package/architecture
  identities and complete mapping to 666 exact Debian source identities. Its
  signed offline archive, empty ordinary APT caches/indexes and selected boot
  assets passed independent inspection.
- Observe unchanged BIOS/UEFI no-NIC cold boots and genuine offline installs
  with revision 8 installer branding, native bootloader and ordinary disk login.
  The BIOS disk also passes its installed baseline, normal reboot, postboot Home
  login and ACPI shutdown without source ISO or network.
- Advance the next profile cohort for the cold-switch client lifetime fix;
  image6 itself retains its recorded input versions.

## Debian distribution foundation

- Add separate Standard and Workstation image recipes on Debian 13/trixie amd64,
  using the same public Builder and ordinary Debian kernel/live tooling.
- Separate own system defaults, browser policy, release identity, presets,
  installer and boot artwork into versioned packages.
- Build signed APT snapshots with explicit input hashes and a scoped keyring;
  record resolved image inputs and package/architecture identities.
- Preserve administrator and owner choices during observed package updates.
  Genuine Standard-base BIOS/UEFI upgrade, reboot and data-preservation checks
  have scoped evidence. A separate installed Workstation upgrade also preserves
  Home/Work state across reboot; final clean-image and active VPN lifecycle
  acceptance remain separate.

## Desktop and applications

- Use the independently packaged Karyo DE and the selected compositor/library
  pair instead of a bundled LXQt desktop.
- Select Chromium with session restoration, Google search defaults, shared
  keyboard defaults, Python's pip package and the python3 command alias.
- Define Home and Work roles for Workstation. Shared program binaries are
  installed once, while desktop application state and service/network contexts
  remain separate. Actual final-image simultaneous network acceptance is open.
- Include the original selected external vendor packages and their notices.
  No account enrollment, personal browser state or private client overlay is
  included. The independently maintained IDE package remains postponed.
- Carry the frozen 32/64-bit Wine input cohort without new engine changes.
  Optional compatibility-engine absence remains explicitly diagnosed rather
  than represented as tested application compatibility.

## Installation and boot appearance

- Provide the ordinary offline Calamares flow and target-account handoff,
  keyboard defaults, installed resolver setup and initramfs integration.
- Restore opaque warm installer surfaces, product artwork and the Karyo Qt
  style. Revision8 binds the branded desktop entry to the upstream application
  identity through a reversible package-owned dpkg diversion. Standard image6
  shows the actual menu/window/taskbar mark and opaque welcome, progress and
  completion pages; later image and physical-display checks remain separate.
- Add Karyo GRUB/Plymouth artwork, finite palette resources and an installed
  owner-theme follower. Native component tests do not substitute for observing
  complete final-image startup and shutdown transitions.
- Serialize live preparation before distribution-owner activation; retain the
  original failing boot records and require fresh cold-image verification.

## Validation limits

Earlier previews and individual package/native fixtures have actual evidence.
Their results do not establish acceptance of a newly assembled whole image.
Both final editions still require their own BIOS/UEFI live, offline install,
disk-only boot and normal update/reboot/shutdown matrix. Manual free-space
alongside preservation and original Debian boot have scoped evidence, but the
first Karyo graphical entry failed and automatic neighbor GRUB detection was
absent. The installed Workstation Home/Work upgrade baseline is separate from
final-image application and active VPN acceptance. Physical hardware, real Windows-host integration and Secure Boot have
separate gates; ordinary headless VM results do not qualify them.

## Local candidate 2026-12-05

Select the matched workspace account, session, lock, Settings and profile-service
cohort for encrypted-home lifecycle and unchanged declared native services.
Encryption remains an optional administrator/distribution choice; the public
recipes do not provision protected profiles or application credentials.

These version selections are local build inputs. ISO installation and graphical
acceptance for this candidate are still pending; earlier QA evidence describes
its original cohorts.
