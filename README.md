# Karyo Linux

Karyo Linux is a Debian-based operating system with the independently packaged
Karyo desktop. Standard and Workstation are two edition plans built by the same
[Karyo Builder](https://github.com/OpenKaryon/karyo-builder).

**Development only.** Test the current installer on a dedicated empty virtual
disk. Installation erases the entire selected disk. Manual layouts, partition
replacement and installation beside another system are disabled. Read the
[installation guide](docs/INSTALLATION.md) before booting a test image.

## Previous image results

The following observations apply to `0.1.0-dev.20261129.4`. Repeat installation,
login, workspace switching and update checks on each new candidate.
Both editions passed exact contents/source checks and fresh offline Calamares
installation on disposable QEMU disks. Standard used BIOS/MBR; Workstation used
UEFI/GPT and retained enforced stock-firmware Secure Boot. Both installed systems
verified the permanent HTTPS APT source, by-hash indexes and an actual keyring
reinstall. The public 86-package archive was not changed by these image builds.

Standard passed ordinary password entry, Start, application launch and Home
DNS/HTTPS. Workstation's first graphical login returned to the greeter with a
captured account-offline precondition error. One ordinary retry reached Home.
Home/Work then launched applications, resolved DNS, fetched HTTPS in distinct
network namespaces, restored a minimized application through its pin and
completed a switch cycle. The first Work desktop-list request failed before a
later opening loaded the list; Start also failed to open after returning Home.
These observations remain open defects, with no root-cause or fix claim.
Read the [archived acceptance receipt](docs/VALIDATION_IMAGE16_INSTALLATIONS.json).
The matched ISO/source set has an independently verified local QA signature;
this is not a production release or an approval of all runtime gates.

Earlier image12 VPN, reboot, retained-data, rootless and carrier observations
retain their original inputs and scopes in
[the network receipt](docs/VALIDATION_WORKSTATION_NETWORK_IMAGE12.json) and
[the reboot receipt](docs/VALIDATION_WORKSTATION12_UEFI_REBOOT.json).
UI acceptance for that build remains partial. Existing post-splash,
physical-hardware and Windows-host validation limits remain open.

## Project scope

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

The next local recipes, `0.1.0-dev.20261202.1`, add `karyo-remote` to both
editions with the matching temporary-desktop compositor and updated shell/session
packages. The same candidate selects accounts 0.1.3-9 and its matched profile
service cohort, which adds optional stock Tailscale service contexts and normal
workspace CLI routing. Upstream client installation remains an independent
administrator choice; no tailnet identity or credentials are provisioned.
This prepares VNC presentation and no-login stock-service support; it is not an ISO build
or an archive publication. The existing image observations above retain their
original package cohorts.

See also the [development change notes](docs/CHANGELOG.md) and the scoped
[installer identity checks](docs/VALIDATION_INSTALLER_IDENTITY.json).

Development sources use HEAD, captured once as an exact revision for a build.
Release tags will be selected later. Every image must record resolved inputs,
package versions/hashes, tools and observed validation results.

Own code and configuration are GPL-3.0-or-later. Third-party packages and any
later imported artwork retain their own licenses and attribution. No private
history, organization configuration, account state or credentials belong here.
