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

The version is declared in each selected image recipe and copied into its
resolved-input manifest. Native Builder output names start with karyo-linux-
and distinguish the standard/workstation edition.
Use a captured signed repository manifest and source revision for both image
commands; resolve HEAD once before the package/repository/image sequence.

These are buildable integration recipes, not a production release. Each
candidate needs its own contents/source checks and scoped runtime evidence.
Older successful installations do not qualify a new ISO. QA_REPORT.md identifies
the current image checkpoint; VALIDATION_IMAGE11_PREPARATION.json records
the captured signed binary inputs retained by the final version4 recipes. The independent installed
update in VALIDATION_PROFILE_UPDATE11.json verifies package/data preservation,
not a fresh image or VPN lifecycle. Physical hardware and real VMware host
integration require their own evidence.


[Earlier native input/dependency observations](VALIDATION_EDITION_INPUTS.json)
capture the original 59/69 package cohorts and their signed repository hashes.
For that earlier cohort, both complete image selections and all five optional
preset plans resolved from an empty dpkg status using native signed Debian/Karyo
metadata. The builder host
package state remains unchanged. Planned installation counts describe APT's
empty-target simulation, not an installed rootfs inventory or runtime result.


The historical first cohort attempt using identity revision1 stopped on
live-build's temporary LOCAL identity diversion. It produced no accepted image. The original
receipts retain that failure. Later recipe changes select their own explicit
identity/installer versions; read their resolved manifests rather than treating
this historical installer6 preparation as the current selection.


## Frozen compatibility input policy

The compatibility cohort introduced in version 0.1.0-dev.20261127.1 enables
i386 packages while retaining the amd64 boot target.
[Frozen compatibility inputs](FROZEN_COMPATIBILITY.md) add
the unchanged accepted Wine32/64 binaries, their exact-version coordinating
metapackage and current launchers. The original 59/69 archive receipts above
describe the earlier native-only cohorts; they do not prove the new inputs,
multiarch image or application runtime. A new captured signed repository and
fresh-image acceptance are required. The Darling engine remains unselected;
its optional frontend reports missing/incompatible runtime explicitly.
