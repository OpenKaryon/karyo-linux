# Archive signing identity

The selected public UID is `Karyo Linux Archive Signing`, without an email
address. This identity was generated locally on 2026-11-29. The certification
primary and signing subkey use Ed25519 and are protected by an operator-entered
passphrase. No private material belongs in this repository or GitHub Actions.

| Role | Complete fingerprint | Expires (UTC) |
| --- | --- | --- |
| Certification primary | `D6F59D6D0E6D4AF757A71C2A1C0478E11F9EFA98` | 2028-11-28 15:13:24 |
| Signing subkey | `23F172BF23E47170BA549FD9F23745B3D99AF005` | 2027-11-29 15:20:58 |

The binary public certificate has SHA256
`155ed08a6cd1c7b5f38cd02cd69db2eb01fd1c1c5b36f72648ade67c5f6cbc4e`.
These are public identity records, not authorization to trust an unverified
download. Verify the full primary fingerprint through the reviewed release
identity before installing a future archive-keyring package.

Generation alone does not activate this key for consumers. On 2026-11-29 the
encrypted bundle was retrieved through the operator's actual vault, restored
into a new private context and used to sign a new random probe. Verification
with only the reviewed public certificate passed; fingerprints and expiry
matched. The everyday signing context has a usable signing subkey and an
unusable secret-primary stub, and its independent probe verification passed.

A separate physical external-disk copy passed a fresh encrypted-file readback.
That medium remains connected for other work, so it is not recorded as an
offline copy. A disconnected recovery copy is still recommended. No vault
record identifier, local secret path or recovery payload is part of this record.

The public keyring package is built. Its opt-in source example changes no APT
configuration until explicitly activated. Real HTTPS consumer acceptance passed on Debian 13 and Ubuntu for the
data-only keyring and native APT transport; see
[the deployment receipt](VALIDATION_APT_CHANNEL_DEPLOYMENT.json). The existing QA signatures and image/source
cohorts retain their original temporary identity and remain byte-identical.

Follow [the local key operations runbook](APT_KEY_OPERATIONS.md) for custody,
recovery and renewal. Record observed acceptance separately from key creation;
never generate a replacement identity to bypass an interrupted signing operation.
