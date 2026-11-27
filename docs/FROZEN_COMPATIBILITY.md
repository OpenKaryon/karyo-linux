# Frozen compatibility inputs

Both edition recipes select the exact Wine 10.0~repack-6+karyo4 amd64/i386 set
in external_inputs/wine_runtime.json. The existing native DE runtime checks
accepted both architectures together, their 88 shared library files and ordinary
32/64-bit menu cases. This composition changes neither Wine nor its three
common downstream patches. Exact original Debian sources, ordered patches and
build recipes match the accepted native receipts and belong in the source
companion. That evidence is separate from the new distribution-image gates.

The ordinary karyo-linux-win32-runtime metapackage depends on exact versions of
both architectures and common runtime files. APT must retain a coordinated set;
it cannot silently replace one library with a different upstream build while
keeping this metapackage installed. A future accepted cohort updates the input
descriptor and metapackage together. There is no package-manager replacement,
maintainer script, automatic prefix migration or engine rebuild at installation.
Removing the metapackage does not autoremove applications or user prefixes.

The image's primary target remains amd64. Builder explicitly enables i386 only
inside its fresh chroot before native APT, and its signed archive provides both
indexes. When adding the set to an older amd64-only installation, the operator
first enables the foreign architecture with `sudo dpkg --add-architecture i386`,
runs `sudo apt update`, then installs `karyo-linux-win32-runtime` from the selected
signed channel. User application data and compatibility prefixes stay separate.

The current macOS core and Qt picker provide the normal optional frontend and
explicit absent/incompatible-backend diagnostics. No Darling engine is selected
by these recipes yet. The frozen Debian candidate has a recorded nested-layer
lifetime failure; a source-preparation receipt is not an accepted replacement
runtime. Engine inclusion remains a separate composition choice, and arbitrary
macOS GUI compatibility is not claimed. No private application or profile is an
input to these public runtime declarations.

The current recipes require a new captured multiarch repository and fresh image.
Earlier native-only images retain their own exact receipts; they do not prove
these additions work in a live or installed session. Complete firmware/offline
installation, application startup and normal update checks remain required for
the final selected artifacts.
