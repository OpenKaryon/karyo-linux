# Complete desktop integration preview

images/standard_desktop_preview.json extends the explicit core selection with
the locked upstream OSS password manager and native system-defaults package.
It uses the same Builder image stage and corrected live/branded configuration.
The previous exact core recipe/receipt remain unchanged for comparison. The
same single system payload can later serve both Workstation users.

The 106 direct selections require the 51-input signed cohort: the previous 49
inputs with installer v4, plus system defaults and the original external DEB.
This is still standard-preview, not a release acceptance. Its next native build
must use Builder's automatic size report and the corrected binary-hook cwd.

The first smaller branded attempt failed before producing an ISO, at its
binary hook. The corrected hook passed against that finished SquashFS in an
independent native binary-directory fixture. Proceed with this fuller preview
rather than repeating an unchanged minimal build. Its complete fresh offline
BIOS/UEFI installation, live/installed splash handoff, Chromium tab restoration,
owner palette sync and later final release matrix remain separate gates.
