# Source and notice companion inputs

source_inputs/upstream_companion.json binds the unchanged external binary inputs
to exact original public source revisions, recursive snapshot archive hashes,
original packaged notices and complete license-file inventories. It includes
the Docker engine/CLI, containerd/runc, Buildx/Compose, RootlessKit, bundled tini,
example_client, Kubernetes and the mesh client. Embedded Go identities, ordinary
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
