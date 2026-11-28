# Karyo Linux

Karyo Linux is a Debian-based operating system with the independently packaged
Karyo desktop. Standard and Workstation are two edition plans built by the same
[Karyo Builder](https://github.com/OpenKaryon/karyo-builder).

**Status: development images and installed updates have scoped QA evidence;
the next candidate is still under verification.** Builder's repository, signing
and image stages are implemented. Both editions have genuine offline
BIOS/MBR and UEFI/GPT installations, ISO-free Home/terminal entry, ordinary
reboot and retained-data observations. Workstation also has Home/Work,
simultaneous stock VPN traffic and rootless-container observations. A subsequent
VPN disconnect exposed a DNS regression; its original failure is retained.
The source correction passed native Debian/Ubuntu checks and signed installed
updates, while its new whole-image network acceptance remains open.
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
