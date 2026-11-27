# Development change notes

These notes describe the current implementation, not an accepted release. The
final Standard/Workstation image matrix remains open. Consult the eventual QA
report and resolved-input manifests for the exact delivered versions and scope.

## Debian distribution foundation

- Add separate Standard and Workstation image recipes on Debian 13/trixie amd64,
  using the same public Builder and ordinary Debian kernel/live tooling.
- Separate own system defaults, browser policy, release identity, presets,
  installer and boot artwork into versioned packages.
- Build signed APT snapshots with explicit input hashes and a scoped keyring;
  record resolved image inputs and package/architecture identities.
- Preserve administrator and owner choices during observed package updates.
  Genuine Standard-base BIOS/UEFI upgrade, reboot and data-preservation checks
  have scoped evidence; final Workstation upgrade acceptance remains separate.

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
  identity through a reversible package-owned dpkg diversion. Full visual
  confirmation, including progress and completion, remains open.
- Add Karyo GRUB/Plymouth artwork, finite palette resources and an installed
  owner-theme follower. Native component tests do not substitute for observing
  complete final-image startup and shutdown transitions.
- Serialize live preparation before distribution-owner activation; retain the
  original failing boot records and require fresh cold-image verification.

## Validation limits

Earlier previews and individual package/native fixtures have actual evidence.
Their results do not establish acceptance of a newly assembled whole image.
Both final editions still require their own BIOS/UEFI live, offline install,
disk-only boot and normal update/reboot/shutdown matrix. Manual/alongside
partitioning, Workstation populated upgrade and remaining visual checks stay
open. Physical hardware, real Windows-host integration and Secure Boot have
separate gates; ordinary headless VM results do not qualify them.
