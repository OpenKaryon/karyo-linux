# Changed-input image cohort

The current selected image identity is `0.1.0-dev.20261129.3`. Previously signed
`0.1.0-dev.20261128.4` and later completed cohorts remain immutable. This document
distinguishes selected inputs, static correspondence and actual runtime gates;
a recipe selection alone is not acceptance of an image.

Both editions retain session/session-entry 0.1.0-2, profile-session 0.1.3-6,
profile-runtime 0.1.3-7 and the definition-only LightDM/networkd integrations
0.1.3-6. These carry native localized user-directory initialization and manager
reload fixes. Session policy 0.1.0-3 selects one live preparation owner; boot
artwork 0.1.0-4 carries the compact GRUB layout. The only package change from
the preceding cohort is LightDM 1.32.0-6+deb13u1 to 1.32.0-6+deb13u1+karyo1,
which reserves the first reusable Plymouth display through session setup.

The source-built downstream DEB is bound to its original Debian DSC and all
three declared source parts, exact ordered patch, native build manifest and
component notices. Unchanged binaries retain their actual earlier producers;
neither the new image recipe nor a later documentation commit becomes their
source identity. See [source correspondence](SOURCE_COMPANION.md) and
[the display-manager receipt](VALIDATION_LIGHTDM_HANDOFF.json).

Both exact images passed offline contents and complete binary/source mapping.
Standard's ordinary live UEFI boot reached Home, opened a terminal, returned the
complete native report and shut down normally. Workstation's BIOS boot initially
reached Home and a terminal with the selected package. A later unplanned guest
reboot interrupted its diagnostic output; only intact leading report fields are
used and full session stability remains unaccepted. The cause is not attributed.
No further handoff boot was requested after the tenth bounded attempt.

The image-matched source archive, independent readback and detached QA signature
are complete. Local delivery volumes also reconstruct the exact signed originals.
See [the artifact receipt](VALIDATION_IMAGE15_ARTIFACTS.json) and
[the scoped QA report](QA_REPORT_IMAGE15.md). This is local development QA;
documentation does not trigger a rebuild, relabel frozen producers or establish
a production release channel.

The display-manager fix establishes later Plymouth release after session setup.
It does not explain or eliminate the entire remaining black interval under
shared TCG. Physical boot speed and unavailable Windows-host VMware acceptance
remain external gates. Previously completed VPN and install scenarios do not
need another broad regression loop. Intermittent launch and rare login cases
retain their bounded investigation records; a normal first click is not proof
that either unobserved failure is fixed.
