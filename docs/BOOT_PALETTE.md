# Primary Home boot palette

This optional distro component follows the primary Home's standard DE appearance.
Work and additional desktops keep their own UI themes without competing over the
machine's single boot theme. A fixed, package-owned settings reader runs as the
ordinary Home account. Only finite scheme/accent values return to the root service.
The live account is used only before an installed owner intent exists.

The timer checks after approximately one minute, and one minute after each run.
Auto uses the DE's local-time rule: light from 07:00 through 18:59, dark otherwise.
Changing appearance immediately before a reboot may precede synchronization. It
does not postpone shutdown or run an interactive privileged prompt.

The settings reader starts only while the Home account already owns a process.
Main login preparation requires an account without processes, so a reader running
at the greeter could make that login fail. A change made just before signing out,
or an Auto change while signed out, is followed after the next sign-in.

The synchronizer operates only when appearance is automatic and the actual
Plymouth choice matches the root boot-policy adoption marker. Explicit native
theme selections and disabled automatic appearance are preserved. Generated
variants remain normal prebuilt Plymouth themes, with the original theme as a
fallback. Removing the follower stops synchronization without selecting a theme.

An installed change uses native update-initramfs and confirms both selected
descriptor and script in every generated image. Root-owned pending state bounds
retries to three for an unchanged selection. A failed run retains pending state
and reports failure; it does not report an unconfirmed rebuild as complete.
The timer first checks whether the palette needs to change without taking
package locks. A missing `/etc/default/karyo-boot` selects automatic appearance.
Set `KARYO_BOOT_APPEARANCE=manual` to opt out. When a change is due, the timer
acquires the palette and package locks and repeats the checks before writing.
If another transaction holds a lock, it defers the change until a later run.
The live overlay selects its shutdown theme without rewriting the boot medium or
performing an expensive initramfs rebuild.

The factory command selects the ordinary light/terracotta default. Its image
caller must generate initramfs and call confirm before declaring the image done.
Neither packaging nor unit-test results establish installed handoff acceptance.
Native synchronization, administrative overrides and image lifecycle observations
must be recorded separately.

Native functional observations are recorded in VALIDATION_BOOT_PALETTE.json.
An actual extracted package payload and temporary ordinary owner selected the
factory light theme and then the owner's dark/moss theme. Native chooser,
update-initramfs and listing confirmed both. A subsequent independent text
selection survived without another rebuild. Private mount copies isolated boot,
resolver-independent settings and state; host configuration/initrd hashes were
unchanged and the temporary account was removed. This did not install the timer
package globally or test a real selected boot transition.

The ordinary timer package was then installed through APT on the own Debian QA
system, upgraded with an unchanged QA-only higher version and purged. Native
unit verification passed; default installation enabled the timer, an explicit
disable survived upgrade, and purge removed unit links. The fixture supplied an
explicit native text-theme choice, and exact original boot configuration was
restored afterward. No selected reboot/handoff claim follows from these checks.


A later unchanged Standard image8 installation exercised the actual Home
Settings UI and installed timer. Dark and then Moss were selected normally.
Two naturally scheduled runs handled the intermediate and final choices and
completed native initramfs generation. Independent native chooser and
lsinitramfs reads confirmed the final descriptor, script and image assets.
The subsequent selected reboot could not be accepted because QEMU became
unresponsive during observation and required a forced QA stop. This leaves
the real selected startup/shutdown appearance gate open; synchronization
success alone does not close it. See the installed_owner_follow_up receipt.


A separate fresh Standard image10 BIOS case completed the selected transition.
The ordinary Home owner selected Dark/Moss in Personalization. The installed
timer naturally completed native initramfs confirmation without a manual sync.
One ordinary reboot then showed the selected dark/moss logo and progress bar
on both shutdown and startup in bounded one-second samples. The same disk
reached its ordinary password login and Home/Terminal, retained its user note,
reported the same native theme and finally shut down normally with exit zero.
See fresh_standard10_follow_up and VALIDATION_STANDARD_IMAGE10.json.
The earlier image8 observer failure remains a separate historical result.
These samples cannot exclude shorter console flashes or qualify physical
displays, Secure Boot, or another edition's selected appearance.
