# System data defaults

The system-defaults component packages the resolver backend already exercised
by the live/installed preview as an ordinary NetworkManager conffile. It does
not replace /etc/resolv.conf, restart a daemon, enable a VPN or touch desktop
resolver objects during installation. The separate initial target/owner jobs
retain their own responsibilities. Legacy minimal live inputs still carry the
same small resolver file so their diagnostic composition stays self-contained.

The APT conffile prefers labwc and libwlroots-0.18 versions carrying the reviewed
+karyo suffix at priority 700. New matching package versions remain upgradable;
this is not an apt-mark hold or a forced downgrade priority. Exact dependencies
and captured versions still bind each compositor/library image input. A package
pin is not an archive authentication mechanism: normal Signed-By verification
remains required. An explicit administrator edit uses normal dpkg conffile rules.

This initial pin protects the currently accepted package/ABI family. It does
not migrate a system already running another ABI and does not claim that an
unreviewed future compositor version works. Choosing a new ABI requires a new
matching input cohort and the same ordinary startup/protected-session gates.
Other Debian packages, including the stock kernel, retain their normal security
update selection. No vendor VPN or container daemon is enabled by this payload.

No maintainer script runs for this component. Native component/conffile staging,
actual APT preference interpretation and later installed upgrade acceptance are
distinct checks; the configuration text alone does not establish those gates.

Native APT 3.0.4 interpretation was checked rather than inferred from a text
match. The selected version rule is a POSIX expression with a literal plus;
a leading/internal wildcard form did not select the same package versions.
See [APT preferences](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html)
for priority/administrator override semantics. Normal installed downgrade rules
still apply because this priority remains below 1000.
