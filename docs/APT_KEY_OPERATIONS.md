# Local archive key operations

This is an operator procedure. The selected UID and locally generated public
fingerprints are recorded in [the signing identity](ARCHIVE_SIGNING_IDENTITY.md).
Generation is distinct from recovery acceptance and release activation. Before
running this procedure elsewhere, review the UID, expiry, local administrator
and recovery locations; do not create a second identity for the existing channel.
The existing QA key does not become release trust through reuse.

## Explicit local contexts

Use three separate, new GnuPG homes: offline certification, everyday signing,
and recovery rehearsal. Keep them outside Git, synchronized folders, Builder
outputs and build images. On Unix create administrator-only directories with
mode 0700 and umask 077; on Windows apply equivalent private directory ACLs.
The commands below use Unix shell variable syntax. Every invocation selects
its home explicitly, so the administrator's default keyring is not consulted.

`PUBLISHER_UID`, `OFFLINE_HOME`, `SIGNING_HOME`, `RECOVERY_HOME` and the private
backup location are reviewed inputs. `PRIMARY_FPR` and `SIGNING_FPR` below
mean the complete fingerprints observed from the newly created key, never a
short ID inferred from a UID search. Confirm capabilities and expiry in the
listing before exporting anything.

```sh
gpg --homedir "$OFFLINE_HOME" --pinentry-mode ask \
  --quick-generate-key "$PUBLISHER_UID" ed25519 cert 2y
gpg --homedir "$OFFLINE_HOME" --with-subkey-fingerprint \
  --fingerprint --list-secret-keys
gpg --homedir "$OFFLINE_HOME" --pinentry-mode ask \
  --quick-add-key "$PRIMARY_FPR" ed25519 sign 1y
gpg --homedir "$OFFLINE_HOME" --with-subkey-fingerprint \
  --fingerprint --list-secret-keys "$PRIMARY_FPR"
```

Enter a nonempty passphrase through normal pinentry. Neither Builder nor an
operator script needs it in an argument, environment variable, GitHub secret,
chat or log. These example validity periods are a proposed policy; creation
records must capture the actual expiry and responsible renewal operator.
Native GnuPG documents the [certification primary and signing subkey commands](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html).

## Backup and separate signing context

Export the public certificate for release consumers. Export the complete
protected secret key only into a private recovery bundle; include the generated
revocation certificate, full fingerprints, expiry and these recovery steps.
Encrypt that complete bundle before storing it in the administrator-controlled
vault and the separate offline copy. A revocation certificate is recovery
material, not a public release attachment. No vault account or record identifier
belongs in this repository.

```sh
gpg --homedir "$OFFLINE_HOME" --output "$PUBLIC_KEY" --export "$PRIMARY_FPR"
gpg --homedir "$OFFLINE_HOME" --pinentry-mode ask --armor \
  --output "$PRIVATE_BACKUP" --export-secret-keys "$PRIMARY_FPR"
gpg --homedir "$OFFLINE_HOME" --pinentry-mode ask \
  --output "$PRIVATE_SIGNING_TRANSFER" --export-secret-subkeys "$PRIMARY_FPR"
```

The everyday home should have a usable signing subkey and no usable secret
primary. Keep the transfer and backup files private; exporting a secret key
does not by itself encrypt the entire surrounding recovery bundle. GnuPG's
[export commands](https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html)
describe the secret-subkey export's primary-key stub.

## Recovery before first publication

Retrieve the encrypted backup through the actual intended recovery route.
Decrypt it locally into a new private rehearsal location and import its key
into `RECOVERY_HOME`, not either existing home. Compare both full fingerprints,
UID, capabilities and expiry against the independently recorded public identity.
Sign a newly generated nonsecret probe with the restored signing subkey and
verify it in a fourth, empty public-only home using the reviewed public key.
Record the public fingerprints, verification result and date; do not export
the recovered secret, decrypted bundle or passphrase as test evidence.

Only after that recovery succeeds create the everyday subkey-only context:

```sh
gpg --homedir "$SIGNING_HOME" --import "$PRIVATE_SIGNING_TRANSFER"
gpg --homedir "$SIGNING_HOME" --with-subkey-fingerprint \
  --fingerprint --list-secret-keys "$PRIMARY_FPR"
```

Keep the offline primary and encrypted recovery copies available for renewal
and revocation. Retire temporary rehearsal/transfer material using the local
administrator's storage policy after confirming the retained copies work.

## Builder signing and consumer trust

Builder's `repository-sign` takes `--gnupg-home`, `--key` and optionally an
explicit `--gpg` executable. It uses noninteractive pinentry-error mode: unlock
the intended signing subkey with an ordinary local probe signature first, then
run Builder while that same local agent can sign. A locked key is an operation
failure, not a reason to generate a replacement or switch to an unrelated key.

Use the reviewed complete primary fingerprint for the channel identity. Builder
accepts its valid signing subkey signature and exports only public key material.
Inspect the actual signing fingerprint in the resulting manifest. Publish the
public certificate and fingerprint with the reviewed release identity and
archive-keyring bootstrap; a download from the new channel alone does not
establish its initial trust. Preserve Release expiry and refresh it on schedule.

The selected identity has passed actual vault retrieval, independent private
restore and a fresh signature verified in an empty public-only context. Its
everyday subkey-only context and public keyring package are prepared. A separate
physical disk copy passed encrypted-file readback but remains connected; do not
label it offline. Actual channel deployment and native HTTPS consumer acceptance are recorded
separately in [the deployment receipt](VALIDATION_APT_CHANNEL_DEPLOYMENT.json).
