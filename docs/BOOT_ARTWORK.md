# Boot artwork payload

This inactive component supplies a quiet sage GRUB menu, an original biological
cell background and a Plymouth logo/progress theme. Installing it does not select
a theme, change kernel arguments or restart a service. The payload has no
initramfs regeneration hook; newly installed upstream dependencies may run their
normal package hooks.
System selection, theme synchronization, actual boot/shutdown and fallback are
separate subsequent integration work. The original `karyo` theme remains the fallback. Twelve additional prebuilt
Plymouth themes cover the DE light/dark schemes and six accents. Their names
are `karyo-<scheme>-<accent>`; no user configuration is executed by the renderer.

SVG sources are GPL-3.0-or-later. The cell illustration is original distribution
artwork. The mark geometry follows public DE drawKaryoMark in src/paint.cpp at
5a651d36e1cf109261909546bebae0ab81c451f6, under the same license. No private donor
artwork, screenshot, external image or organization configuration is embedded.
The wordmark uses the ordinary DejaVu Sans font supplied by the rendering SDK.

The selected install component renders PNGs with native rsvg-convert in Builder's
small optional distro SDK. Other components do not need that tool. SVG sources
and the license are included with the package; exact resulting DEB and SDK hashes
belong to the normal Builder manifest. GRUB uses the stock Unifont menu font.

Plymouth displays progress or an indeterminate shutdown segment. Its explicit
password/question callbacks remain available; ordinary status-log text is not
drawn by this theme. This source alone does not prove a quiet kernel/initramfs
handoff or that either native theme parser accepted the payload.

Upstream interfaces: [GRUB themes](https://www.gnu.org/software/grub/manual/grub/grub.html#Theme-file-format),
[Plymouth script API](https://wiki.freedesktop.org/www/Software/Plymouth/Scripts/).

Native package acceptance is recorded in `VALIDATION_BOOT_ARTWORK.json`. The
ordinary APT installation and Plymouth script renderer were exercised on an own
Debian 13 QA VM. An isolated mount namespace supplied temporary daemon settings,
and Xvfb provided a 1024x768 X11 renderer. Boot and shutdown mode captures were
produced; the boot capture was visually inspected. The daemon exited normally,
and the machine's default theme selection was preserved. This is a real native
parser/render check, not proof of a firmware/kernel/display-manager transition.
Password interaction, actual GRUB rendering and owner palette synchronization
remain open. The initial serial-console run selected text output and is not
counted as graphical acceptance.

The unchanged packaged GRUB resources were subsequently loaded by real BIOS and
UEFI GRUB from a small own grub-mkrescue fixture. It carries the exact extracted
artwork and Debian's ordinary Unicode font on its boot medium. Both renders,
selection changes and a submenu were observed at 1024x768; their capture and
fixture hashes are in the receipt. The fixture's entries only print QA text,
so this closes the native theme parser/render gate, not an OS boot, installed
GRUB selection or Secure Boot gate. Earlier attempts using an additional media
device were not counted because BIOS GRUB did not expose that device.

The Plymouth question callback also rendered its temporary QA prompt. Answer
entry and password interaction remain separate unaccepted cases.

The finite palette definition is shared with the future owner follower. Rendering
uses the same original SVG shapes and native script template, changing only their
colors. Each theme has its own native descriptor, four PNGs and script. Packaging
alone does not select a variant, regenerate initramfs or follow settings. Actual
palette synchronization and installed boot handoff remain separate acceptance gates.


## Compact GRUB presentation

Artwork 0.1.0-4 restores a compact menu near the top of the screen, a centered
native title and a flat selected-row fill. The original cell illustration is
darkened for legible text and cropped to preserve its proportions. A short
timeout bar and the ordinary Unifont menu remain; no new bootloader or firmware
configuration is introduced.

GRUB's native @KEYMAP_SHORT@ translation template supplies the help label.
The previous middle-length sentence clipped at 640x480. The native short form
still describes boot, edit/options and the command line, including translated
text. Low-resolution native renderer observations and exact packaged assets
must be reported separately from booting an operating system or a new ISO.
Earlier image12 captures retain their original appearance and clipping evidence.

`VALIDATION_GRUB_COMPACT.json` records the 0.1.0-4 package and native compact
menu observations. Russian help fits at 640x480 under both BIOS and UEFI;
English UEFI rendering also passed at 1024x768. The package's rendered PNGs
are byte-identical to the fixture resources and its theme differs only by
line-ending normalization. Each renderer exited zero. These are GRUB menu
checks; they do not replace a new distribution image or physical boot gate.
