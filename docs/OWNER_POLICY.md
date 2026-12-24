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

LightDM requires preparation before its next graphical start. On an installed
system the owner service reads the persisted owner intent. On a live boot the
live helper first restores the resolver and then invokes the same owner entry
to select the disposable live-config account. The installed owner unit is
skipped on that boot, so the two DE enable operations run only once. A DE-only
preview without the distribution owner package retains its original live user
path. Preparation asks DE to enable the runtime and managed main login while
LightDM is still inactive. Existing PAM/password authentication and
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


The Workstation post hook remains attached to both preparation units. Only the
unit that actually runs reaches its post hook: live preparation on live media,
installed owner preparation on the installed system. A failing owner entry is
reported instead of falling back to a different account or a host network view.

Saved native live-boot timing identified two sequential runtime/main-login
activations before Plymouth quit. Removing that duplicate addresses avoidable
pre-login work; it is not proof of the cause of the later black display interval.
The packaged service conditions and live/installed delegation workflow passed
the bounded native fixture described in [the receipt](VALIDATION_BOOT_PREPARATION.md).
Actual PID1/OS boot with the changed inputs remains a separate gate before a
new image is claimed accepted.

## Login screen

The session policy installs `40-karyo-greeter.conf` and depends on
`karyo-lightdm-greeter`. LightDM continues to own authentication. The
Standard and Workstation images retain the GTK fallback. If the installer
sets the generic `lightdm-greeter` in `/etc/lightdm/lightdm.conf`, the policy
registers Karyo at priority 70 above GTK at 60. A manual selection for that
alias is preserved. Check it with `update-alternatives --query lightdm-greeter`.

To select GTK explicitly, set `greeter-session=lightdm-gtk-greeter` under
`[Seat:*]` in the main configuration or in a local drop-in if the main file
does not set it. Check the effective configuration with
`lightdm --show-config` and test after a normal reboot.

## Wallet at password login

Standard and Workstation use the session policy package to select
`karyo-lightdm` for interactive LightDM logins. Its PAM stack includes
Debian's existing `lightdm` stack, including the managed network handoff,
then adds optional KWallet authentication and session hooks. The package
leaves the common PAM files, autologin, workspace entry and screen
lock unchanged. Install the matching session and profile packages together
and reboot before testing a login. The running profile host must understand
the new service name.

PAM starts KWallet 6 using the login password. The ordinary session helper
passes a limited graphical environment through the vendor initializer.
The helper only requests the default Secret Service collection when it
corresponds to an already open native `kdewallet` on the same bus owner.
The Qt 6 QCA plugins provide the backend needed by libsecret clients.
No application credentials or wallet passwords belong in the image.

Test a fresh password login by storing a disposable value through libsecret.
After powering off and signing in again, check the collection is unlocked
and read back the same value. Remove the test entry. A custom wallet, a
different password, a disabled provider or a stale default alias can still
require manual attention. Existing wallets and configuration are never
reset by the session helper.

To return to the Debian login stack, set `pam-service=lightdm` in the
administrator's `[Seat:*]` section and verify the effective setting with
`lightdm --show-config`. Reboot before downgrading the profile host.
This keeps the user's wallet files intact.
