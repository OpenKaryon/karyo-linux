# Initial installed owner

The session-policy component packages a distribution-owned first-login handoff.
It consumes the public DE commands rather than creating another profile or
network implementation. It is not selected by the original live preview yet.

After the installer creates its actual account, its target job runs:

```sh
karyo-linux-owner set-owner ACTUAL_ACCOUNT
```

Run this inside the installed target, not on the live desktop. It checks the
existing ordinary account and writes only root-private /etc/karyo-linux/owner.json.
No UID, password, account database, token or desktop runtime receipt is stored
in this policy. Repeating the same selection preserves its exact bytes. Changing
an existing owner requires a deliberate administrator migration and cannot be
caused by a package upgrade. Removal retains that selection and user data.

LightDM requires the preparation service before its next graphical start. The
service selects the disposable live-config account on a live boot, or reads
the installed owner intent. It asks DE to enable the runtime and managed main
login while LightDM is still inactive. Existing PAM/password authentication and
Calamares's selected graphical autologin remain separate. Installing/upgrading
the payload reloads unit definitions but never restarts a display manager or
activates a desktop context inside the install transaction.

A system with neither live boot nor installed owner intent skips preparation.
The installer acceptance must prove that its real owner intent exists; this
skip is not evidence of a managed installed desktop. The public DE's current
cold no-carrier startup restriction remains open before offline installer
acceptance. This component deliberately adds no host-network fallback.

Three ordinary policy cases pass: actual account selection without fixed UID or
password, byte-preserving repeat configuration, and preservation of a previous
owner on a conflicting selection. Native DEB construction and actual first
installed login are separate gates; these input tests do not prove either.
