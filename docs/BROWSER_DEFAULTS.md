# Chromium defaults

The common browser-defaults component is intended for both editions and every
desktop. It installs one system payload, with independent normal Chromium
profiles under each desktop account. It does not copy a prepared browser
profile, import an account or edit existing user preferences/bookmarks.

RestoreOnStartup=1 and the Google search-provider fields belong to
/etc/chromium/policies/recommended/60-karyo.json. They are recommendations,
not mandatory policy. Explicit user choices have higher priority. Changing the
startup setting through Chromium's actual Settings API was observed to succeed.

/etc/chromium/initial_preferences selects an independent minimal first-profile
template with automatic bookmark import disabled. Chromium's remaining normal
defaults apply. This does not merge Debian's legacy master_preferences seed,
and does not overwrite that package-owned file. It does not remove bookmarks
from existing profiles or disable the browser's ordinary manual import feature.

Native Chromium156 on Debian13 demonstrated the distinction with real X11
windows on an owned Xvfb display: stock first run imported Debian bookmarks,
a candidate in /usr/lib/chromium did not suppress them, and the supported
/etc/chromium/initial_preferences candidate did. Headless did not exercise
that first-run import at all, so its absent bookmarks are not acceptance.
The sandbox stayed enabled and the temporary account/files were removed.

The shared Builder records both /etc payload files as dpkg conffiles. A package
upgrade can therefore retain administrator changes; purge removes its own
configuration while leaving user profiles alone. The recipe is
packages/browser_defaults.json.

The genuine Builder package from source2ca3610 installed through normal APT on
the owned Debian13 QA VM; complete CTest passed. Native headed Chromium156
read the actual installed files, selected Google as a recommendation, exposed
other search choices and used startup value1. A user change to startup value5
succeeded and survived a fresh browser process. No Debian bookmarks appeared,
and the vendor master_preferences stayed byte-identical. The receipt records
the DEB, source/SDK identity and installed conffile hashes. The temporary account
and display were removed; the sandbox remained enabled.

Earlier automated restart probes failed to recover their expected tabs and
required a forced stop. Those unsuccessful displayless harnesses do not provide
the accepted observation below and should not be repeated unchanged.

The policy/preference boundary follows Chromium's documentation:
[configuration defaults](https://www.chromium.org/administrators/configuring-other-preferences/).

A later complete desktop preview exercised ordinary window close and taskbar
relaunch in its actual offline Home. Two local-file tabs visibly returned after
the normal first-run sign-out choice, and again on a subsequent unmodified
launch. No account, headless/CDP session or sandbox bypass was used. Exact ISO
and capture identities are in the browser receipt; prior failed displayless
harnesses are not counted as this observation.
