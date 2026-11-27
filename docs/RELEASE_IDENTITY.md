# Distribution vendor identity

The [os-release format](https://www.freedesktop.org/software/systemd/man/latest/os-release.html)
provides vendor defaults in /usr/lib/os-release, with /etc/os-release taking
precedence. Revision2 uses that boundary: the package-owned native dpkg diversion
saves Debian's vendor file and installs Karyo's vendor identity without forking
base-files. Debian updates replace their diverted vendor file; removing the
distribution identity package restores that current Debian vendor file.

The package never replaces an administrator /etc override or takes an /etc
diversion from another owner. Vendor files follow normal non-conffile dpkg
semantics; administrator customization belongs in /etc, with ordinary Debian
diversion handling where needed for base-files' packaged symlink. An unrelated
vendor diversion, unexpected vendor layout or pre-existing backup stops setup.
The unreleased revision1 /etc-diversion candidate is not silently migrated.

Actual native live-build testing found why revision1 could not be selected in
an image: bootstrap_debootstrap creates a LOCAL /etc/os-release diversion to
os-release.debootstrap and a temporary regular file containing IMAGE_ID/BUILD_ID.
The earlier container-only receipt remains historical evidence for revision1;
it did not cover that ordinary native build context.

The optional fresh-image hook acts only after the new vendor package is installed
and only on that exact native LOCAL view. It copies Karyo's vendor fields while
retaining the native live/build identifiers, leaving upstream chroot_hacks to
remove its own diversion. It does not rewrite installed systems. Calamares'
fresh-target module then replaces only the known copied live view with the
ordinary vendor symlink; installed vendor data contains no live-only identifiers.

The corrected package/native-bootstrap replay, full fresh image, installer
progress/finish and installed update observations are required before acceptance.
No failed image or manually repaired target is a successful fresh build.


[Corrected native observations](VALIDATION_VENDOR_IDENTITY.json) capture the
failed first image and successful revision2 replay. Three disposable Debian
containers cover the ordinary vendor symlink, an independent administrator
LOCAL /etc override, and the exact native bootstrap diversion/live fields.
Own-package upgrade/removal and a real base-files update preserve their separate
ownership. The fresh live hook and target vendor symlink are exercised, and all
dpkg audits finish clean. No failed chroot was repaired to claim success; a new
full build from the corrected cohort remains required.
