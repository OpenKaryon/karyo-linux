# Branded integration preview

images/branded_preview.json is a separate diagnostic input, not the final
Standard edition. It includes Chromium and its recommended defaults, the
corrected installer dependency closure and both boot components. Its explicit
normal live kernel arguments select Plymouth and quiet routine console output.
The existing minimal preview remains available for differential diagnosis.

The live/branded directory intentionally captures its own small live-session
baseline rather than depending on filesystem links outside that input. Changes
to the shared session baseline must be applied to both captured configurations.
The GRUB overlay replaces only config.cfg and theme.cfg. Stock live-build still
generates real kernel/initrd menu paths, failsafe entries, media verification
and firmware utilities. Both BIOS and EFI use its grub-pc template. The binary
hook extracts selected package artwork from the finished SquashFS after native
bootloader generation and
checks all resulting GRUB scripts. It does not use an external artwork source.

The chroot hook checks the selected Plymouth theme, regenerates native initramfs
files and verifies the script/theme entries in every generated image. This
fails the build if adoption or packaging is incomplete. Installed GRUB policy
remains separately owned by the boot-policy package and ordinary Calamares jobs.
Recovery entries and persistent journals are not disabled by the live recipe.

The template contract was inspected in the native Debian live-build package
(/usr/lib/live/build/binary_grub_cfg and its installed bootloaders/grub-pc
templates). It is not inferred from kernel filenames. Genuine image generation,
live startup, boot/shutdown transitions, fresh BIOS/UEFI installs and real
Chromium closed-window restoration remain acceptance gates for this input.

The first native branded attempt reached its binary hook and failed because
the hook assumed the workspace root as its current directory. Native
binary_hooks explicitly changes to binary/ before executing it. Its paths now
use that real working directory and read assets from live/filesystem.squashfs,
independent of live-build's temporary tooling chroot. The failed source/workspace
is retained; a scratch native hook check precedes a new complete image attempt.
