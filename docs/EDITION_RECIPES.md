# Current edition image recipes

images/standard.json and images/workstation.json are native Builder image-stage
inputs for the same Debian 13/trixie amd64 base and live/branded configuration.
They use the same complete base package set. Workstation adds only its desktop
policy, original vendor inputs and container prerequisites; it does not copy
the DE, base binaries or browser into a second user directory.

Both select the accepted installer appearance candidate, finite boot palettes,
installed Plymouth handoff policy, OS identity and everyday metapackage. The
shared rootfs exclusion policy removes regenerable binary APT caches while
retaining the signed offline installation archive. Historical preview recipes
remain attached to their earlier observed artifacts and are not silently
rewritten to imply those images used newer packages.

Workstation selects the exact original upstream versions in
external_inputs/workstation_vendors.json plus the unchanged managed mesh-client
input. Its rootless first-login setup and application-role policy retain
ordinary per-user data. The IDE input is explicitly deferred by the user until
its separate maintainer supplies a Linux package; no placeholder is included.
Optional private overlays, organization accounts and credentials are absent.

The current development version is 0.1.0-dev.20261127. Native Builder output
names start with karyo-linux- and distinguish the standard/workstation edition.
Use a captured signed repository manifest and source revision for both image
commands; resolve HEAD once before the package/repository/image sequence.

These are buildable integration recipes, not an accepted release. The new
cohort's complete dependency plan, hygiene, firmware/live/installed sessions,
normal updates, Work services/network and installer progress/finish remain
actual-image gates. The earlier desktop preview's passing BIOS/UEFI offline
install observations are evidence for that earlier snapshot only. Secure Boot,
physical hardware and real VMware host integration require their own evidence.


[Native input/dependency observations](VALIDATION_EDITION_INPUTS.json) capture
the exact 59/69 package cohorts and their signed repository manifest hashes.
Both complete image selections and all five optional preset plans resolve from
an empty dpkg status using native signed Debian/Karyo metadata. The builder host
package state remains unchanged. Planned installation counts describe APT's
empty-target simulation, not an installed rootfs inventory or runtime result.


The first new-cohort attempt using identity revision1 stopped on live-build's
temporary LOCAL identity diversion. It produced no accepted image. Current
recipes select vendor-identity revision2 and installer6; their new native replay
and complete-image observations supersede neither old manifests nor failed logs.


## Current compatibility cohort

Version 0.1.0-dev.20261127.1 explicitly enables i386 packages while retaining the
amd64 boot target. [Frozen compatibility inputs](FROZEN_COMPATIBILITY.md) add
the unchanged accepted Wine32/64 binaries, their exact-version coordinating
metapackage and current launchers. The original 59/69 archive receipts above
describe the earlier native-only cohorts; they do not prove the new inputs,
multiarch image or application runtime. A new captured signed repository and
fresh-image acceptance are required. The Darling engine remains unselected;
its optional frontend reports missing/incompatible runtime explicitly.
