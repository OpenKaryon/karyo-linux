# Distribution identity

The [os-release format](https://www.freedesktop.org/software/systemd/man/latest/os-release.html)
gives Karyo its own NAME, PRETTY_NAME, ID and version,
with ID_LIKE=debian and VERSION_CODENAME=trixie. Debian still supplies the
ordinary kernel, base-files package and /usr/lib/os-release. The distro does
not fork base-files or replace its vendor file, and Debian updates remain
independent of rebuilding an ISO.

Debian owns /etc/os-release as a symlink. Before unpacking the distro's regular
conffile, a package-owned native [dpkg diversion](https://manpages.debian.org/trixie/dpkg/dpkg-divert.1.en.html)
saves that path separately.
An unrelated diversion, pre-existing backup, administrator-owned regular file
or nonstandard identity symlink stops installation before changing the identity.
Only the ordinary Debian vendor link (or an absent override) is adopted. The distro's /etc/os-release follows ordinary
dpkg conffile handling, including preserving explicit administrator edits.

Normal removal retains that configuration and diversion. Explicit purge removes
the distro conffile and asks native dpkg-divert to restore the original Debian
vendor link. Native rename refuses a remaining conflicting object;
the script does not delete unknown identity files to make cleanup succeed.
There is no login-time rewrite, package download, kernel change or service
restart. Source identity alone does not establish edition/application behavior.

[Native package lifecycle observations](VALIDATION_RELEASE_IDENTITY.json)
cover install, a metadata-only version upgrade retaining an administrator
comment, a real Debian base-files update, normal removal and explicit purge.
The restored vendor symlink resolves to Debian's updated file. A separate
container confirms that a pre-existing administrator regular file is refused
without modifying its bytes or creating a diversion. Both finish with a clean
dpkg audit, without network access or personal-system changes.

Image selection and fresh-install detection remain open. The existing desktop
preview predates this component and still identifies its installed root as
Debian; its successful boot observations remain separate.
