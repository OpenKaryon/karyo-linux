# Karyo Linux

Karyo Linux is a Debian-based operating system with the independently packaged
Karyo desktop. Standard and Workstation are two edition plans built by the same
[Karyo Builder](https://github.com/OpenKaryon/karyo-builder).

**Status: native live-image previews and installer integration in progress.**
Builder's repository, signing and image stages are implemented. Genuine hybrid
preview images have been built and inspected. Home was observed on real BIOS
and UEFI QA boots, including BIOS without a NIC. Fresh offline Calamares
erase-disk installations completed on BIOS/MBR and UEFI/GPT. Both installed disks reached normal password login, Home and terminal
without ISO or NIC. Final edition recipes, broader installer modes and release
acceptance remain in progress; Standard and Workstation are draft release plans.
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
They deliberately do not stand in for accepted release recipes.

Development sources use HEAD, captured once as an exact revision for a build.
Release tags will be selected later. Every image must record resolved inputs,
package versions/hashes, tools and observed validation results.

Own code and configuration are GPL-3.0-or-later. Third-party packages and any
later imported artwork retain their own licenses and attribution. No private
history, organization configuration, account state or credentials belong here.
