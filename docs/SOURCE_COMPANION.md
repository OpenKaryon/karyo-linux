# Source and notice companion inputs

> Archived integration notes: third-party names and identifiers have been
> anonymized. These placeholders are not installable package names, commands
> or a supported adapter contract. Current generic integration uses private
> NetworkManager and registered desktop workers.


source_inputs/upstream_companion.json binds the unchanged external binary inputs
to exact original public source revisions, recursive snapshot archive hashes,
original packaged notices and complete license-file inventories. It includes
the Docker engine/CLI, containerd/runc, Buildx/Compose, RootlessKit, bundled tini,
external_provider, Kubernetes and the mesh client. Embedded Go identities, ordinary
isolated version output and official tag resolution provide the recorded links.
This does not claim reproduction of a publisher's binary.

The existing Builder source-snapshot stage prepares each public recipe under
source_inputs/upstream without running upstream configure/build scripts.
Original source-tree license/copyright/notice paths are retained, including
separately licensed subdirectories. Original packaged Electron/Chromium and
application notices are preserved too, without flattening colliding basenames.

For the selected password-manager OSS artifact, the upstream root license
states the commercial-directory boundary explicitly. The upstream desktop
package defaults to build:oss and its workflow uses the oss- artifact prefix.
The generic Builder source-view stage applies only the explicit
source_inputs/bitwarden_oss_view.json directory exclusion. All 8977 retained
member hashes were independently rechecked, the original snapshot remains
unchanged and no application binary/code was patched or rebuilt. The full
mixed-license snapshot remains an internal preparation input, not a release
source archive. Original retained license texts are included unchanged; this
is not a blanket relicensing of third-party files.

The current preparation captures 11 unchanged upstream project snapshots, the
separate OSS source view and 1461 original source notice files. Own package
source archives are matched to the exact raw Git-archive hashes recorded by
their package manifests; the compositor source closures and ordered patches
match the accepted native build receipts. These source artifacts remain outside
Git and must be matched to the final selected image inputs before publication.

Example preparation commands use the documented Builder stages:

```sh
karyo-builder source-snapshot source_inputs/upstream/moby.json --cache out/cache --output out/snapshots --fetch
karyo-builder source-view source_inputs/bitwarden_oss_view.json --snapshot out/password-manager-snapshot --output out/source-views
```

Use the exact selected snapshot manifest and SDK identity, not a similarly
named directory. Source preparation and notice collection are separate from
native application/desktop acceptance and do not change their known limits.
The final image-matched companion, checksums/signature, QA report and install
instructions remain release artifacts; no private repository, credentials,
account provisioning or private signing material is a source input.


## Exact Debian source metadata

The preliminary [native mapping](VALIDATION_DEBIAN_SOURCE_MAPPING.json) reads
Source, Built-Using and Static-Built-Using from each hash-checked original binary
in the intermediate Standard image. Exact Debian source identities are matched
to authenticated APT Sources records, preserving their archive filenames, sizes,
SHA256 and original configured mirror references. Binary filenames are not a
basis for inventing source versions or download locations.

All 636 Debian source identities for that intermediate installed set matched.
The one unresolved older installer version is retained explicitly: the current
companion selects installer version 0.1.0-7 and does not pretend its source is the
same as the intermediate 0.1.0-6 input. This metadata check neither mirrors every
Debian source archive nor accepts the final edition image or vendor runtime.
Both final installed sets still require their own source and notice matching.


## Later complete intermediate edition maps

Standard and Workstation image6 each have complete exact source mappings:
1,167/1,207 installed package-architecture identities and 666/683 Debian source
identities respectively. Their union requires 2,181 original Debian source
archive files totaling5,094,033,749 bytes, all captured and SHA256-checked against
the authenticated Sources records. Source, Built-Using and Static-Built-Using
bindings are included; the earlier unresolved installer snapshot is not treated
as the new selected installer source.

The next profiles cohort updates nine own binary/source bindings while retaining
the other own packages, compositor patches and compatibility engines. Its draft
companion includes fourteen own source archives, twelve upstream source/view
inputs and1,483 original source notice files. These counts describe that staged
companion; the final ISO maps still select their exact required files and must
detect any changed Debian versions. Final source/notices/checksum/signature
publication remains open. Capturing an external publisher's exact public source
does not claim a bit-for-bit reproduction of its vendor binary.

## Image8 local QA artifact set

Both exact image8 maps now select a complete companion: authenticated Debian
sources, public platform source archives, original upstream notices and frozen
compatibility inputs. All 3,751 source/metadata inputs were checked while
packing; a separate sequential readback checked all 3,753 non-inventory files
against the archive's internal SHA256SUMS. The two ISO hashes and source archive
hash are covered by a detached signature from the existing QA signing identity.
The private signing key stayed on its native owner.

See VALIDATION_IMAGE8_SOURCE_PUBLICATION.json for the exact artifact hashes,
sizes, source-map bindings and public QA fingerprint. This is local preparation,
not publication to a production release channel. Original source-view and vendor
reproducibility limitations still apply; source correspondence does not close
unavailable hardware or unfinished installation acceptance gates.


## Image10 local QA artifact set

The exact Standard/Workstation image10 companions also cover shipped DEBs that
are carried only in the offline archive, including alternative firmware inputs.
The Standard map covers 1174 installed and 13 archive-only binary controls;
Workstation covers 1214 installed and 11 archive-only controls. Both include
Source, Built-Using and Static-Built-Using references with no unresolved record.

All 3769 source/metadata inputs were checked while packing. A separate sequential
readback verified all 3771 non-inventory archive files. Both authenticated raw
Debian metadata snapshots and the exact merged index are retained alongside
original public platform sources, source views, licenses and packaged notices.
The two ISO hashes and source archive hash have a detached QA signature verified
again in a separate empty GPG home using only the exported public key. The
private signing key remained on its native owner.

VALIDATION_IMAGE10_SOURCE_PUBLICATION.json records the exact hashes, sizes,
bindings and QA fingerprint. This remains local QA preparation with separate
runtime gates; it is not a production channel or a bit-identical rebuild claim.


## Patched display-manager source binding

The selected Standard and Workstation recipes pin LightDM
1.32.0-6+deb13u1+karyo1. This is a downstream binary, not a version published
in the authenticated Debian source index. Its companion must bind the exact
selected DEB hash to the successful Builder source-package manifest, original
recipe and ordered patch bytes. Retain the original Debian DSC and all three
declared source parts, including the detached upstream archive signature,
as well as original copyright notices, buildinfo and changes files.

The original Debian source identity is 1.32.0-6+deb13u1. The native build
manifest records the downstream revision, complete SDK inventory and runner
hashes; an image source map must explicitly distinguish this patched-source
binding from an authenticated Debian binary/source match. Source correspondence
does not replace ordinary selected-package BIOS/UEFI acceptance. Previously
signed artifact cohorts remain unchanged.


## Image15 local QA artifact set

Both exact 0.1.0-dev.20261129.3 maps are complete: Standard covers 1,175 installed
and 13 archive-only controls; Workstation covers 1,215 installed and 11
archive-only controls. Their source companion includes the downstream LightDM
binding with original DSC parts, ordered patch, native build records and the
unaltered GPL3/LGPL2/LGPL3 component license texts. The frozen preparation
inventory remains unchanged; final image maps and the bundle wrapper establish
the completed correspondence without rewriting earlier source identities.

All 3,803 source and metadata inputs were hash-checked while packing. A separate
sequential decompression checked 3,805 non-inventory files across 3,806 archive
entries. Both ISO hashes and the source archive hash have a detached QA
signature verified again in an independent public-only environment. No source
was executed by readback, and the private signing key was not exported.

The source archive and Workstation ISO also have locally prepared 7-Zip store
volumes whose extracted original hashes match the signed originals. These are
transfer files, not new signing authority or an online publication. Consult
[the artifact receipt](VALIDATION_IMAGE15_ARTIFACTS.json) and
[the QA report](QA_REPORT_IMAGE15.md) for exact hashes and runtime boundaries.
The Workstation observation interruption does not invalidate source matching,
but source matching does not turn that interrupted runtime gate into a pass.
