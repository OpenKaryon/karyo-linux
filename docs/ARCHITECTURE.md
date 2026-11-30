# Distribution architecture

> Archived integration notes: third-party names and identifiers have been
> anonymized. These placeholders are not installable package names, commands
> or a supported adapter contract. Current generic integration uses private
> NetworkManager and registered desktop workers.


## Product and mechanism

Debian 13/trixie amd64 is the initial image base. The ordinary Debian kernel,
systemd, APT/dpkg, debootstrap and live-build remain upstream components.
The first installer is Calamares with separately packaged distribution settings.
LightDM is the initial login-manager integration because its main-login path
already has installed DE acceptance. Choosing another greeter needs its own gate.

Builder resolves inputs, builds native packages, creates an APT repository,
assembles the image and exports evidence. This repository describes what each
edition selects. Workstation extends Standard rather than copying its pipeline.
Builder provides the native repository, signing and image commands. Distribution
preview recipes exercise them; final edition closure and installed acceptance
remain separate from implementing the mechanisms.

## System boundaries

Home and child desktops use the public DE's independently owned network, DNS
and service contexts. The physical carrier remains host-owned. One active VPN
per desktop is sufficient; upstream WireGuard, OpenVPN and external_provider remain
unforked. Menu visibility alone does not isolate a daemon or its control socket.

Installed applications share one system payload. Each desktop has its own user
configuration and service instances. Workstation creates Home and Work only
after the installer creates the real owner account; no fixed UID or prepared
account database enters the image. Additional protected desktops use DE's API.

Browser defaults prefer Chromium, Google search and restoring previous tabs.
Defaults must be user-overridable and must not overwrite an existing profile.
Both editions include bilingual input defaults, Python/pip and the desktop
password manager without any previously signed-in state.

Do not copy prototype global daemon provisioning, namespace naming assumptions,
personal paths or organization endpoints. External package slots are explicit
versioned/hash-checked inputs. Private overlays stay outside public Git. An image
containing a restricted package is not automatically a public release: package
redistribution and disclosure in its complete inventory need separate approval.

## Build and update contract

Development builds resolve each source HEAD once. A manifest binds every stage
to those snapshots, recipe hashes, package versions/hashes and tool identities.
An unchanged filename is not sufficient for a cache hit. Repository snapshots,
signing and publication are distinct operations; private signing keys are never
embedded. Installed systems continue to receive Debian security and Karyo APT
updates without waiting for a new ISO.

Image names start with karyo-linux-. BIOS and UEFI boot/install are required.
Secure Boot, physical Wi-Fi/GPU and Windows-host VMware channels keep separate
acceptance. Bit-identical output is not claimed without two independent builds.
Compatibility engines retain their existing bounded input/acceptance status.
