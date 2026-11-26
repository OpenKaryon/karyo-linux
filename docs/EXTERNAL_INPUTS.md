# Explicit external package inputs

external_inputs/bitwarden_oss.json is a factual lock record, not a new executable
Builder CLI or automatic downloader. Fetch that exact upstream URL outside Git,
check its recorded size/SHA256, then pass the ordinary file/hash input to the
existing repository stage. The original upstream DEB remains unchanged. Signing
our archive does not claim that we built or upstream-signed that binary.

The selected OSS build is distinct from upstream's commercial-prefixed build.
Its default license and linked [license files](https://github.com/bitwarden/clients/blob/desktop-v2026.11.0/LICENSE.txt)
must be considered with dependency notices. The exact source target is recorded,
but corresponding-source/notice completeness before public redistribution is
not accepted by downloading a DEB or linking to a Git tag alone.

The package is intended to be one system payload shared by Standard and by
Workstation Home/Work, with separate ordinary-user profile data. There are no
vaults, remembered email addresses, organization endpoints or signed-in state.
No external product implementation enters this repository and no private input
is named by this public record.

VALIDATION_PASSWORD_MANAGER_INPUT.json binds ordinary native APT installation,
clean dpkg status, launcher, first graphical startup and ordinary Ctrl+Q exit.
The bounded graphical fixture used a fresh ordinary UID, an authenticated
private Xvfb display and loopback-only network; native sandbox behavior remained
enabled. A complete empty login form was visually observed. The temporary
account and its processes were removed, while diagnostics stay outside Git.
This is not yet a final-image or managed Home/Work acceptance, and no actual
account or vault operation was performed.

The existing Builder source-snapshot stage also prepared the exact upstream
release target from source_inputs/bitwarden_upstream.json. Its archive has no
unresolved LFS objects and records every source member plus root license hashes.
No upstream configure/build command ran. The snapshot includes the separately
licensed commercial directory: it is an unmodified source-preparation input,
not a GPL-only source mirror approved for public redistribution. It stays
outside Git and the ISO. This closes source identity/preparation only; it does
not prove that the downloaded OSS binary was reproduced or close the final
corresponding-source/notice publication gate.
