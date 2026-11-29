# First Wayland boot-display handoff

Both edition recipes select the downstream karyo1 package for the next QA
image cohort. It targets Debian 13 LightDM 1.32.0-6+deb13u1. The ordinary Debian
packaging, PAM decisions and child setup protocol remain authoritative.

The first Wayland display reports ready before PAM session opening and its
service setup finish. The candidate reserves an already active reusable
Plymouth VT until the existing child reply or EOF. The display-manager startup
fallback respects that reservation. X handoff and the no-display fallback keep
their existing behavior. Releasing presentation on EOF does not authorize a
failed session. The candidate does not wait for the compositor's first frame
and cannot by itself promise to eliminate every black interval.

## Captured source inputs

Place the four original DSC/part files named in debian_source.json under
out/lightdm/trixie/inputs, obtained through authenticated Debian Sources
metadata. The recipe records the exact hashes; retain the declared detached
archive signature as a source part. Builder checks the complete DSC closure,
not the PGP signer's identity. The source-package stage requires Builder's
support for DSC-declared .tar.*.asc companions.

Use an immutable native Debian 13 amd64 SDK with the DSC build dependencies:

```sh
karyo-builder source-package boot/lightdm/debian_source.json --image SDK --jobs 1 --output out/lightdm/trixie/build
```

The downstream revision karyo1 packages the tested integration. The earlier
binary-only QA used karyoqahandoff2; neither revision is a stable LightDM release.
Original source copyright and component-specific licenses remain unchanged.
Retain the Debian copyright file and the original COPYING.GPL3, COPYING.LGPL2
and COPYING.LGPL3 texts with the upstream source, native buildinfo and ordered
patch list. Consult the original component and file notices; the downstream
patch does not relicense the whole source tree under a single license.

## Ordinary lifecycle checks and remaining gate

The candidate compiled through Builder's native source runner. The ordinary
Debian rules disable dh_auto_test, so package build success was not treated as
test acceptance. Six existing upstream fake-service cases were run separately:
wayland-autologin, plymouth-active-vt, plymouth-inactive-vt, plymouth-no-seat,
autologin-pam and autologin-session-error. Two additional ordered fixtures live
under tests/lightdm_handoff. They cover the delayed Wayland/PAM handoff and a
failed PAM session returning to a greeter on the next VT.

Run each fixture through the upstream tests/src/dbus-env and tests/src/test-runner
with test-gobject-greeter in the already built source tree. Copy the two new
configuration files into tests/scripts first. Modern dbus-daemon returns pathname
sockets for unix:tmpdir. The upstream mock redirects sockets under /tmp; its
explicit BUILDDIR exemption must also cover the two fake buses. In this isolated
QA tree only, set tests/data/system.conf and session.conf listen locations to
unix:tmpdir=ABSOLUTE_BUILD_DIRECTORY. Do not change the host's system bus or the
packaged D-Bus policy. Preserve each case's exit status and native logs.

All eight focused cases passed on the same compiled candidate. The new error
fixture initially expected the previous VT incorrectly; retained logs showed
the old Wayland display still held it while the fallback greeter chose VT8 and
activated it. The committed fixture records those exact events. This does not
turn the original failing test operation into a successful operation.

One owned BIOS live baseline and one private binary-overlay boot now reached
Home and a normally launched terminal. The running process hash matched the
source-built candidate. In its native log, Plymouth deactivation moved after the
existing setup reply. The sampled black span was 49.561 seconds in the baseline
and 13.655 seconds in the candidate under shared TCG. This establishes an
improved presentation boundary, not a physical boot-speed claim or elimination
of the entire remaining transition. The binary overlay intentionally kept the
original package database; it was not a package upgrade acceptance. Its result
is separate from the selected regular-package observations below.


The normal source-package CLI also built karyo1. All 132 regular packaged
files and symlinks match the native-tested QA candidate except the Debian
changelog; the daemon and every packaged configuration/policy byte are identical.
See [the scoped receipt](../../docs/VALIDATION_LIGHTDM_HANDOFF.json).


The selected Standard 0.1.0-dev.20261129.3 image passed its offline contents and
exact source mapping, including all 132 regular LightDM payloads. One ordinary
offline UEFI boot then reached Home and opened a terminal after one normal
click. The installed version was 1.32.0-6+deb13u1+karyo1 and the actual running
daemon matched the selected package executable. PAM session opening preceded
the Plymouth wait completion in the native monotonic log. This verifies the
selected package's presentation boundary rather than only the earlier overlay.

The Standard UEFI sampled post-splash black span was 13.3743 host seconds;
Workstation's initial BIOS span was 14.6447 seconds. These observations use
different images and firmware under shared TCG, so neither establishes physical
performance or the cause of the remaining interval. The first Workstation Home
and terminal were visible and intact leading native fields identify the selected
daemon and session ordering. A later unplanned guest reboot interrupted its
diagnostic transmission. The full report and first-session stability remain
unaccepted; missing bytes and a completion marker were not manufactured.

Both image/source maps, the complete matching source archive and independent
readback are recorded with the QA artifact signatures. Original component
licenses and notices remain unchanged. Physical handoff and actual publication
are separate gates. No further boot loop was requested after the tenth attempt;
future reproduction needs original lifecycle and exception data. The normal
initial terminal click does not establish intermittent launch behavior after
switching managed desktops.
