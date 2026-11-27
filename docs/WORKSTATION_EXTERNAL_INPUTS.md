# Workstation upstream package inputs

external_inputs/workstation_vendors.json is a factual lock record, not an
additional Builder CLI or a downloader. Pass the unchanged files and hashes to
the existing repository stage. The eight DEBs were selected through native
signed APT metadata with source-specific public keys, downloaded at exact
versions, inspected with dpkg-deb and checked again after transfer. No vendor
setup script, package maintainer script or application ran during this check;
the native builder package database was unchanged.

The Docker set contains Engine, CLI, containerd, Buildx, Compose and rootless
extras from the official trixie/stable repository. The upstream
[Debian installation guide](https://docs.docker.com/engine/install/debian/) and
[rootless guide](https://docs.docker.com/engine/security/rootless/) describe these
packages and the standard unprivileged setup. A binary lock does not establish
rootless Work behavior or prevent a vendor system daemon from starting. The
fresh image policy and actual managed-user lifecycle must establish that
separately; the builder host Docker services were not changed by this check.

The official [example_client APT source](https://docs.example_client.com/deployment-guide/desktop/linux-desktop-install)
supplies its original desktop package. The inspected desktop identity is
com.example_client.Desktop.desktop. Work visibility must use that exact identity;
there are no preconfigured servers, remembered users or signed-in profiles.

The official [Kubernetes package instructions](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/)
identify the versioned stable stream. The input check resolved stable.txt once
to v1.37.3 and retained the v1.37 repository, key and exact kubectl package.
There is no kubelet, cluster creation, kubeconfig or cluster credential input.
Compatibility with a user's cluster is separate from checking the CLI artifact.

Keys in the record are public vendor signing keys, scoped to their individual
sources. The captured fingerprints, signed metadata hashes and original package
hashes do not mean Karyo built those binaries. Original notices remain in the
DEBs. Exact corresponding-source targets and complete notice publication still
need acceptance before a public distribution release. Runtime/profile, host
daemon, upgrade and final-image observations remain separate gates.
