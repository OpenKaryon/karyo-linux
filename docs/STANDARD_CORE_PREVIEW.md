# Standard core integration input

images/standard_core_preview.json selects the ordinary desktop applications,
stock Debian firmware/microcode and the existing branded live configuration.
It is still standard-preview: external password-manager input, final defaults,
package lifecycle and the complete installation/release matrix remain open.
Its input filename or dependency plan is not a completed Standard release.

The four development SDK/header packages are excluded from this desktop image.
The optional own greeter is not selected: LightDM GTK remains the accepted
initial login UI. The provider-specific Work client wrapper is not a Standard
input. These components can remain in the carried signed archive without being
installed or duplicated per desktop. VMware adapters and the ordinary public
application suite stay selected; Windows-host channel acceptance stays separate.

The RAR extension has an explicit dependency on Debian 7zip-rar. It is the
concrete reason this recipe adds non-free to main and non-free-firmware; the
minimal branded diagnostic does not enable it. See the [Debian package](https://packages.debian.org/trixie/7zip-rar)
and its linked copyright for the upstream license boundary. This component
does not change the GPL license of our own sources. No proprietary GPU driver
is implicitly requested by this selection.

The recipe pins the matching compositor/library and all selected own DEB
versions. Installer v4 must be in its selected signed archive; falling back to
v3 is not permitted. Its native target job preserves the selected keyboard and
adds the shared layouts. Live English/Russian and Alt+Shift use the documented
live-config keyboard-layouts/keyboard-options arguments, confirmed in Debian's
installed keyboard-configuration component. All desktops inherit the system
default while an explicit DE session.env choice stays higher priority.

Base/firmware metadata availability was checked with separate Signed-By Debian
APT lists. A complete empty-status dependency simulation and genuine image
build remain required for this exact composition. Firmware package presence
does not establish Wi-Fi, GPU, camera or physical-laptop acceptance.

VALIDATION_STANDARD_CORE_INPUTS.json now binds the genuine installer v4 package,
official metadata availability and exact empty-status APT simulation: all
104 direct selections resolve to 910 planned installations with
the 49-input signed archive. Host dpkg status was unchanged. The first broad
cohort attempt correctly failed without the explicit non-free RAR input;
the changed-input run and exact final core run passed independently. This
does not import the development packages excluded by the exact recipe and
does not establish actual downloaded payload, live entry or hardware behavior.
