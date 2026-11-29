# Image15 local QA artifacts

The 0.1.0-dev.20261129.3 cohort selects the source-built LightDM handoff package
and retains all other selected package inputs. Configuration checkouts are
recorded separately from each binary's actual producer and source mapping.
[The exact receipt](VALIDATION_IMAGE15_ARTIFACTS.json) contains artifact hashes,
source correspondence, signatures and delivery-volume hashes.

| Artifact | Bytes | Local delivery |
| --- | ---: | --- |
| Standard ISO | 2,103,332,864 | Unchanged original |
| Workstation ISO | 2,634,596,352 | Two 7-Zip store volumes |
| Source companion | 5,376,708,085 | Three 7-Zip store volumes |

Both images passed their offline contents and full shipped binary/source maps.
The source archive passed independent decompression and internal hash readback.
The detached checksum signature was independently verified using only the
exported public QA key, and all three original payload hashes were checked.
Each large delivery archive was also extracted to a stream and matched to the
signed original. Nothing was uploaded and the secret key was not exported.

Standard's ordinary UEFI observation reached Home, opened a terminal after one
normal click, returned the complete native report and shut down normally.
Its selected daemon matched the packaged executable; native PAM opening
preceded the Plymouth wait completion. The sampled post-splash black span
was 13.3743 host seconds and remains unexplained under shared TCG.

Workstation's BIOS observation initially reached Home and opened a terminal.
Intact leading report fields identify the selected package and running daemon,
with PAM opening before the Plymouth wait completion. Its initial sampled black
span was 14.6447 host seconds. A later unplanned guest reboot interrupted the
diagnostic output: the guest boot identity changed while the QEMU container
remained alive. The cause is unproven. No missing bytes or completion marker
were invented; full runtime collection, first-session stability and first-boot
normal shutdown remain unaccepted. The subsequent guest boot was shut down
normally, which is a separate observation. No more boot/reboot attempt was
requested after handoff round10.

Frame groups were visually reviewed with bounded sampling, not OCR or proof of
unseen intervals. Firmware/bootloader text before the OS splash remains outside
the OS output control claimed here. The two firmware/image measurements do not
establish physical boot speed or a complete fix for the remaining black span.

The original intermittent Start/pin problem still needs a freshly captured
failing completion path; an ordinary first terminal click is not that test.
The rare main-login case has no fresh original exception. Physical hardware,
actual Windows-host integration and the optional independent IDE input remain
separate gates. Permanent archive identity, verified recovery, keyring bootstrap,
real Pages deployment and refresh remain operator work. This development QA set
is not a production release, a full runtime pass or a vendor reproducibility
claim. Earlier immutable ISO/source/signature cohorts remain unchanged.
