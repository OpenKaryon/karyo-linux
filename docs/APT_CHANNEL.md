# APT channel and publisher identity

The small distribution/DE package archive is intended for GitHub Pages. Large
optional applications use a separate signed APT source backed by release assets.
Consumers still install the real Debian package through native APT/dpkg; a tiny
package must not invoke nested package installation from postinst. A file in
GitHub Releases must be under 2 GiB, so large ISO/source companions require
another reviewed layout or storage destination.

The selected hosting target is the separate
[package repository](https://github.com/OpenKaryon/karyo-packages). Its intended
APT base is `https://openkaryon.github.io/karyo-packages/apt/`, corresponding to
Builder's prepared `site/apt/` directory. The earlier preparation records below
remain historical; the current deployment is recorded separately.

The development channel is now deployed at
`https://openkaryon.github.io/karyo-packages/apt/`. The replacement snapshot contains 80 packages and
uses the permanent identity `Karyo Linux Archive Signing`, without email.
[The deployment receipt](VALIDATION_APT_CHANNEL_DEPLOYMENT.json) records real
HTTPS consumer acceptance, source availability and exact publication hashes.
The [public site](https://openkaryon.github.io/karyo-packages/)
provides the reviewed keyring bootstrap and opt-in source instructions.
The current [replacement release](https://github.com/OpenKaryon/karyo-packages/releases/tag/apt-20261130.1)
contains 60 rebuilt own packages and one complete corresponding-source companion.
Its signed descriptor and source index identify the exact current hashes. The
previous pool and source assets were withdrawn after native Debian and Ubuntu
HTTPS acceptance; refresh cached package indexes before installation. The older
deployment receipt below is retained as historical evidence, not the current
cohort inventory.

Actual vault retrieval and independent recovery passed, and signing uses a
separate subkey-only home. No secret key is present in GitHub or CI. Existing
immutable QA signatures and ISO/source cohorts retain their original identity;
they are not silently replaced or promoted by this channel publication.

## Local preparation

Builder's `repository-publication` command consumes a pinned signed snapshot,
explicit trusted fingerprint and intended HTTPS base. It prepares a static
`site/apt/` tree, `.nojekyll`, public consumer keyring/source and an exact manifest.
It verifies both Release signatures, signed index content, rolling expiry and
site byte budget. A previous prepared site supplies retained package and by-hash
files so an old cached index survives a channel promotion.

Publication remains a separate operator action. Upload only the verified site,
not the signing home, temporary files, private recovery material or local logs.
Keep the corresponding public source, notices and exact source-revision mappings
available with each selected binary cohort. A new metadata-only signature must
not change a previously published binary at the same package/version path.

## Key custody

Signing occurs on the administrator's local machine using an explicit GnuPG
home. Keep the encrypted primary-key backup, revocation certificate and recovery
instructions in an administrator-controlled encrypted vault with a separate
offline recovery copy. The vault is storage, not an APT signing service. Normal
signing uses a locally unlocked signing subkey; the primary key need not remain
in the everyday signing environment.

Only the public key, complete fingerprint and resulting signatures belong in
public Git, Pages or installation media. Establish the initial fingerprint
through the reviewed release identity and archive-keyring package before
ordinary consumers trust the source. Do not bootstrap trust solely from an
unverified key download or replace a key when a signing operation fails.

Record primary/subkey fingerprints, expiry and a tested restore procedure when
the actual publisher key is created. No secret key or vault record identifier
belongs in public recipes. Expiry, renewal and revocation must have an operator
owner. A key transition requires overlapping trusted public keys and an ordinary
keyring-package update before the old signing key is retired.

Online Release metadata retains an explicit expiry. Refresh it before that
deadline even if package versions do not change; use a reviewed validity period
that the local signing cadence can maintain. Do not suppress APT freshness or
signature checks to keep an abandoned channel usable. No unattended workflow
that requires a private key in GitHub is implied by this custody policy.

The [local key operations runbook](APT_KEY_OPERATIONS.md) makes the proposed
creation, separate signing context and recovery acceptance steps explicit.
Local key generation does not establish recovery through the intended storage
locations or activate the permanent identity for consumers.

## Acceptance boundary

Native local signed HTTP install/upgrade/purge and old-index retention passed
on Debian and Ubuntu using temporary keys and genuine fixture packages. A
separate flat-source fixture also passed native signed installation, upgrade
and redirects. These checks establish the package transport mechanisms. Actual
GitHub deployment and verified permanent-key recovery were still open at that
preparation stage; the first real deployment is recorded below. Future online
renewal and the real optional IDE payload remain separate work. The immutable
version4 ISO/source/signature cohort was not changed by those fixtures.


## Actual package-site preparation

The selected 84-package input set now has a locally prepared static site for
`https://openkaryon.github.io/karyo-packages/apt/`. It occupies 594,095,132 bytes
under the selected 950,000,000-byte preparation limit. Independent Debian13 and
Ubuntu26.04.1 consumers checked every site file, both Release signatures and a
signed local HTTP APT update through by-hash indexes. The expected current
profile-host version was available as a candidate; no package was installed.
[The preparation receipt](VALIDATION_APT_CHANNEL_PREPARATION.json) records the
exact manifest, tool inputs and scope.

This result uses the existing isolated QA key and a seven-day QA expiry. It
selects neither a permanent publisher nor a production refresh cadence. Do not
install that QA key as permanent release trust or upload the whole preparation
directory. A real publication still requires the reviewed permanent identity,
verified recovery, trusted keyring bootstrap, publicly available reviewed source
inputs and a separate deployment. The repository and HTTPS channel are not
claimed live by this preparation.


## Retained indexes during channel promotion

A second local preparation adds the selected downstream LightDM to the same
84 existing package inputs. The resulting 85-package site occupies 594,342,547
bytes. Builder consumes the previous preparation with its exact manifest hash,
retains two older indexes absent from the new set, and preserves the shared
package paths. All six previous by-hash indexes remain available.

Independent Debian 13 and Ubuntu 26.04.1 consumers verified all 104 site files
and both Release signatures, updated fresh isolated APT state through by-hash,
and found LightDM 1.32.0-6+deb13u1+karyo1 as the candidate. Each also fetched all
six previous indexes over local HTTP and checked their exact hashes. No package
was installed. [The promotion receipt](VALIDATION_APT_CHANNEL_PROMOTION.json)
binds these observations to the actual two preparation manifests.

This remains an offline QA preparation with the existing QA key and seven-day
expiry. It does not create release trust, select the production refresh cadence,
accept display-manager runtime behavior or deploy the GitHub Pages channel.
The earlier preparation and signed image/source cohorts remain unchanged.


## Pages delivery transport

Keep generated binary pools out of the hosting repository's Git history.
The measured preparation already contains three DEBs above the
[100 MiB Git object limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).
The repository holds deployment definitions and reviewed public identity;
the verified site tree is a separate artifact input.

Use [the Pages Actions artifact workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
to hand the accepted static tree to upload-pages-artifact and deploy-pages.
Its upload archive must contain regular file contents, with neither symbolic
nor hard-link entries; dereference the preparation's local storage links when
packaging. Recheck the selected publication manifest, Release signatures and
site byte budget before upload. Only the final site tree is deployed; the
signing home, consumer review files and local logs are excluded.

The initial QA preparation did not run this delivery plan on GitHub. The
first permanent-identity deployment below records its later execution and HTTPS
acceptance; selecting a delivery mechanism alone never promotes a QA key.


## Large QA artifact delivery

ISO and source companions are separate from the small Pages package site.
GitHub's [release asset limit](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
requires each file to be smaller than 2 GiB. The current local QA delivery keeps
the Standard ISO unchanged and wraps the larger Workstation ISO and source
archive in store-mode 7-Zip volumes. Extracting each complete volume set
reproduces the corresponding signed original SHA256. The original checksum
file, signature and public QA key remain byte-identical.

Per-volume hashes detect transfer errors and do not replace verification of
the original signed checksums with the independently reviewed fingerprint.
[The local artifact receipt](VALIDATION_IMAGE15_ARTIFACTS.json) records sizes,
hashes and extraction results. No release assets, Pages workflow, source archive
or permanent key have been uploaded by this preparation. These files do not
change the package site's measured byte budget or create production trust.


## First permanent-identity deployment

The first 86-package development archive is live. The previous 85 binaries keep
their exact bytes; the public keyring is the only added package. Both native
Debian 13 and Ubuntu consumers verified the actual HTTPS descriptor and keyring,
performed APT update through by-hash, reinstalled the keyring from the channel,
and purged that data package. No unrelated packages were installed. The Ubuntu
fixture excludes documentation through dpkg policy, so its source example was
extracted from the same verified DEB rather than assumed installed.

The site occupies 594,285,921 bytes. Corresponding package-source assets are
stored in Releases outside the Pages budget, with original upstream source-view
and reproduction limits preserved. Every source archive member passed independent
readback, all 86 binary inputs have a binding, and anonymous source access passed.
The later first-deployment receipt supersedes the preparation-only status above;
the old QA preparation records remain historical and unchanged.

Release metadata expires on 2026-12-29 at 17:10:28 UTC. Refresh locally by day 21
(2026-12-20 for this publication), even without new binaries. A daily read-only
workflow reports when seven days remain. Private signing material stays local.
Both temporary Pages Actions artifacts were removed after completed deployments;
the live site and immutable release inputs remain available.


## Default archive in subsequent images

Both full image recipes select the public keyring and `karyo-linux-archive`.
The latter is a separate data package that installs the Deb822 source under
`/etc/apt/sources.list.d`, with the reviewed Signed-By keyring and by-hash reads.
It depends on the keyring and uses normal dpkg conffile preservation. It has no
maintainer scripts and restarts no service. The keyring package alone continues
to install only public material and its optional example.

The recipe version advances to `0.1.0-dev.20261129.4` because composition changes.
Both new ISO files have now been built, inspected and installed offline on
disposable QEMU disks. This does not relabel the immutable version3 images.
The image's captured installation archive stays independent from the expiring
online channel; ordinary subsequent APT updates use the public archive with
native signature and freshness checks.

The [image archive acceptance receipt](VALIDATION_IMAGE_ARCHIVE.json) records
native Debian 13 and Ubuntu consumer checks for the exact new data package.
HTTPS index authentication and by-hash reads passed. Reinstall and ordinary
remove preserved an administrator-edited conffile; purge removed it without
deleting the separately owned public key. Neither package has service-restarting
maintainer scripts. The existing public 86-package publication is unchanged.


The [new installed-image receipt](VALIDATION_IMAGE16_INSTALLATIONS.json) records
actual Standard BIOS and Workstation UEFI disk boots, preserved source/key bytes,
real HTTPS by-hash updates and keyring reinstalls. Workstation retained enforced
stock-firmware Secure Boot. Its separate UI acceptance remains partial: first
login, desktop-list and post-switch Start observations are explicitly open.
Passing APT checks does not close those desktop defects. The new source data
package is included in the media; the existing public 86-package publication
remains unchanged.
