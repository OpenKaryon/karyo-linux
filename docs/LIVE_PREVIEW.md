# Standard live preview

This is an image-stage integration input, not the Standard release recipe. It
selects Debian 13 amd64, the stock kernel, a captured public DE package cohort
and its matching compositor pair. Native Builder runs live-build in a dedicated
Debian VM, using an explicitly captured and signed local package repository.
The configuration source reference defaults to HEAD and is resolved once.

The generated image carries the same signed repository under /opt/karyo/archive
and its public key under /usr/share/keyrings. It contains no private signing key,
build-host login, SSH key, company enrollment or personal application state.
The initial QA archive had a seven-day Release lifetime. Subsequent installed
media use the explicit installation-media validity role and retain all signed
indexes. The QA signing key is still temporary and is not a release key. No global APT signature or expiry bypass is configured.

The explicitly selected user-setup package lets live-config create the
disposable user account. The image hook checks its executable before accepting
a build. Console autologin is disabled
to keep that account quiescent until the root-owned preparation service enables
the normal DE runtime and main-login handoff. LightDM is ordered after that
service and uses the installed karyo session. The live account is not an
installed-system owner. Calamares must remove live-only policy and establish its
selected owner separately; this preview intentionally has no installer yet.

Chromium, full application/firmware selection, boot branding, installed defaults,
Workstation and offline installation remain following stages. An El Torito
catalog is structural evidence only; BIOS and UEFI live boot are separate real
guest observations, and Secure Boot remains separate.

The initial built preview reached GRUB under BIOS and UEFI and booted the UEFI
kernel to a tty login. Its live graphical preparation failed because user-setup
was absent: Debian live-config deliberately skips that component without its
recommended package, while the minimal image disables recommends. This input
is now explicit; the original ISO remains a failed graphical-login observation.

The next repository selects the DE cold-network package cohort. Preparation
waits for NetworkManager to start, not for network-online.target, so a missing
carrier cannot prevent entry merely by waiting for connectivity. Actual offline
graphical startup remains an image gate until that rebuilt input is booted.
No failed preparation falls back to the host network context.


The subsequent built preview (SHA256
24a6c95047d6e3abc80cb60e7a36989791356f40d2172608f3259dd1eaea3d54)
has 677 installed packages, weighs 591,151,104 bytes and passed exact requested
package/pin checks. Its entire 52-file included archive matched the signed
inventory, key and InRelease signature. BIOS without a NIC and ordinary UEFI
boot reached the console, but live-config had copied a regular resolv.conf.
The DE correctly refused that unsupported layout. Preparation now restores the
selected resolved stub symlink after live-config, before activating the runtime.

A diagnostic change to the temporary live overlay let runtime activation and
LightDM proceed. A same-account diagnostic console then interfered with pending
Home attachment; later retained resources are not evidence of a fresh-image
failure. That modified guest is not accepted as a clean graphical boot. The
next captured installer image must be observed from its first boot without
opening another console session under the same account during preparation.

The captured installer preview subsequently reached full Home on its clean BIOS
(no NIC) and UEFI first boots. Its 775-package image and complete signed media
archive passed offline inspection. See VALIDATION_INSTALLER_PREVIEW.json for
exact source/artifact/capture binding. No additional same-user console was
opened during this first Home preparation. The earlier failed images retain
their stated boundaries and are not retroactively accepted.
