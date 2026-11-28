# Karyo Linux

Karyo Linux is a Debian-based operating system with the independently packaged
Karyo desktop. Standard and Workstation are two edition plans built by the same
[Karyo Builder](https://github.com/OpenKaryon/karyo-builder).

**Status: both final development images and the source/signature set are built;
installed Workstation acceptance remains in progress.** Builder's repository,
signing and image stages are implemented. Both final editions passed exact
contents/source checks and BIOS/UEFI live Home. Each UEFI case additionally
passed enforced live Secure Boot and automatic virtio DHCP/DNS/HTTPS.
Final Standard additionally passed offline
BIOS/MBR and installer-entry UEFI/GPT installation, ISO-free password entry,
ordinary reboot and retained-data observations. Workstation now passed both
offline installs, initial Home/Work/rootless and automatic late-carrier DNS/HTTPS.
BIOS additionally passed ordinary reboot, retained files and rootless reentry.
Its final UEFI stock VPN checkpoint now covers separate DNS, actual traffic,
disconnect/reconnect and a selected Work exit without manual DNS repair; see
[the scoped receipt](docs/VALIDATION_WORKSTATION_NETWORK_IMAGE12.json).
UEFI also passed one ordinary reboot, retained Home/Work data and rootless
payload, preserved enforced Secure Boot, saved VPN recovery, a virtual carrier
cycle and normal shutdown. Read [the exact scope](docs/VALIDATION_WORKSTATION12_UEFI_REBOOT.json);
known panel/handoff and physical/Windows-host limits remain explicit.
Earlier Workstation VPN/rootless observations and the DNS teardown failure
remain attached to their original images. The source correction passed native
Debian/Ubuntu checks and signed installed updates, with the final installed IPv4
teardown and mixed-client checks now recorded separately. The old failure
remains part of its original image's evidence.
The first base is Debian 13 (trixie), amd64, with the ordinary
Debian kernel, APT and Debian Live tooling.

This repository owns package selection, system defaults, boot/installer branding,
edition layouts and image acceptance. The
[desktop](https://github.com/OpenKaryon/karyo-de) owns shell/application code and
profile isolation; Builder owns package/repository/image mechanisms. IDE and
external client implementations remain independently maintained inputs.

See [architecture](docs/ARCHITECTURE.md), the
[migration inventory](docs/MIGRATION_INVENTORY.md) and
[acceptance milestones](docs/ROADMAP.md). Draft JSON documents under editions
and package_lists are reviewable product inputs, not supported Builder image
recipes yet. Their format is explicitly marked `karyo-edition-draft/1`.
The supported image-stage integration inputs live under images; see the
[live preview](docs/LIVE_PREVIEW.md) and [installer preview](docs/INSTALLER_PREVIEW.md).
The [development installation guide](docs/INSTALLATION.md) describes the live and
installed flow without claiming that unfinished final-image gates have passed.
The [current edition recipes](docs/EDITION_RECIPES.md) select exact components
and original vendor inputs. Read the [QA checkpoint](docs/QA_REPORT.md),
[candidate preparation](docs/VALIDATION_IMAGE11_PREPARATION.json) and
[installed profile update](docs/VALIDATION_PROFILE_UPDATE11.json) for their
different inputs and verification scopes. None implies a production release.

See also the [development change notes](docs/CHANGELOG.md) and the scoped
[installer identity checks](docs/VALIDATION_INSTALLER_IDENTITY.json).

Development sources use HEAD, captured once as an exact revision for a build.
Release tags will be selected later. Every image must record resolved inputs,
package versions/hashes, tools and observed validation results.

Own code and configuration are GPL-3.0-or-later. Third-party packages and any
later imported artwork retain their own licenses and attribution. No private
history, organization configuration, account state or credentials belong here.
