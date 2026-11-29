# Single live preparation workflow

Session policy 0.1.0-3 removes the duplicate runtime/main-login activation
observed before Plymouth quit. The installed preparation unit excludes live
boots; the live helper restores the resolver before calling the same owner
selector. The Workstation hook stays on both units, but only the selected unit
runs it. This does not establish the cause of the later black display interval.

The source and DEB identities are recorded in
[the workflow receipt](VALIDATION_BOOT_PREPARATION.json). The native Debian 13
build passed the selected owner-policy and installer-target CTests and package
inspection. A separate network-disabled fixture used systemd 257's actual
condition evaluator and the packaged owner entry in temporary chroots.

The old live Workstation flow delegated runtime, main login and the Workstation
hook twice. The new full live flow delegates each once, including a custom
live username absent from the default account list. The standalone DE preview
fallback, installed owner flow and unconfigured installed skip also passed.
A failing runtime operation stops preparation before main login, the post hook
and the ready marker.

DE enable and Workstation helpers were fixed recording stubs. The chroots used
a regular output sink for shell redirection rather than device nodes. This is
workflow/condition evidence, not PID1, authorization, network or OS-boot
acceptance. Initial fixture attempts stopped on an executable tmpfs setting,
missing systemd temporary-root directories and a missing shell output sink;
those failures were retained and no product checks were bypassed.

## Native image observation

Standard 0.1.0-dev.20261129.1 reached Home and Terminal in separate BIOS and
UEFI live boots. In each, the real live preparation unit succeeded once and
the installed unit was conditionally skipped. All eight updated package
versions and both changed live-file hashes matched the inspected image.

The UEFI live system then completed one offline Calamares installation onto
its own empty target. The finish page and native bootloader completion were
observed, with no remaining installer mounts. A first boot of that target
used the installer-created shim entry and preserved firmware variables.
Secure Boot remained enabled with stock keys, and ordinary password login
reached Home and Terminal. Installed preparation succeeded once; the live
unit was absent. The selected owner and all eight updated versions matched,
and all eight English user directories belonged to the ordinary user.
Both live and installed guests subsequently shut down normally.

This new target observation covers Standard in UEFI. The unchanged Workstation
hook selection retains the separate condition-fixture evidence above. The
later long live Plymouth-to-Home black interval remains open; shared TCG
observations establish no physical speedup. Sampled pre-password frames also
contain firmware and GRUB loader text, so they do not establish total text
absence. Previously signed media remain unchanged.
