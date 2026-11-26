# Distribution migration inventory

The reviewed prototype snapshot is
`dcd0fc2653ef39f95575ce68f1cdddfd2aa74e1d`. Existing public starting points are DE
`5a651d36e1cf109261909546bebae0ab81c451f6` and Builder
`3f6255f1d650ff19f7c9e21cad47e1b32e621c39`. Private source paths and provisioning
are intentionally not part of this public map. No private history is imported.

| Behavior/input | Owner | Migration action | Ordinary acceptance |
| --- | --- | --- | --- |
| Native DE components and applications | DE/Builder | Consume separately built public packages, not the former monolithic bundle | Current package cohort and actual installed session |
| Native compositor/library | DE/Builder | Consume the reviewed matching pair with explicit versions/ABI | Package pairing, actual startup and protected entry |
| Base package selection | Linux | Start with minimal Debian and explicit runtime requirements | Clean rootfs and installed dependency inventory |
| Legacy auxiliary desktops/settings | Linux | Do not copy obsolete environment package lists; keep only required integration libraries | Actual Settings, portals, power and association coverage |
| Network and resolver ownership | DE | Use current main/child profile runtime; do not port the old provisioner | Simultaneous Home/Work traffic and DNS, reconnect and teardown |
| Initial owner and managed Work account | Linux/DE | Configure after installer account creation through supported DE entry | No fixed UID, password or pre-enrolled state |
| Standard input/localization | Linux | Shared keyboard/locale defaults for both editions | Selected installer language/layout remains usable |
| Chromium defaults | Linux | Recommended search/tab defaults without copying a browser profile | Fresh first run and preserved existing user choices |
| Password manager | External input/Linux | Select one shared payload in Standard and Workstation | Both Home and Work launch unprovisioned independent profiles |
| IDE | External input/Linux | Workstation Home and Work launchers; retain upstream package and update input | Actual ordinary Home/Work launch, no duplicated payload |
| Work messaging and mesh VPN | External input/Linux/DE | Work launchers/service instances; omit all organization addresses | Unconfigured first launch, own Work network and DNS |
| Work container tools | External input/Linux/DE | Preserve rootless per-Work behavior; do not enable a host-wide root daemon | Separate daemon/socket, payload and logout/reboot |
| Kubernetes CLI | External input/Linux | Include a verified provider for kubectl in Work | Executable version and ordinary command invocation |
| Optional additional clients | Private overlay | Explicit external inputs outside public recipes | Generic DE launch and own desktop resources |
| Calamares | Linux | Separate upstream installer from branding/modules/settings; replace old greeter-specific hooks | Offline install, owner account, first installed boot |
| GRUB and Plymouth | Linux | Review and adapt artwork/theme/sync helpers with provenance | Live/installed boot and shutdown; normal boot without console fragments |
| Theme synchronization | Linux/DE | Package a narrow system integration; retain administrator/user choices | Theme change, initramfs update, next boot and fallback |
| VMware helpers | DE/Linux | Select current optional packages rather than copying session workers | Actual host clipboard/DnD/resize and installed shutdown |
| Firmware and microcode | Debian/Linux | Explicit redistributable package selection for live and installed systems | Wi-Fi/GPU/USB and physical device inventory |
| Compatibility runtimes | External inputs/Builder | Consume exact accepted inputs; do not reopen engine polishing | Declared input completeness and bounded runtime checks |
| Package repository | Builder | New supported repository stage using native repository tools | Signed APT install/upgrade and preserved configuration |
| Image assembly and flavor overlay logic | Builder/Linux | Move mechanisms to Builder; keep edition data here | Both editions through the same documented command |
| Cache cleanup and size report | Builder/Linux | Separate build caches from required media metadata | Installed APT works; report compressed/uncompressed contribution |

## Launcher matrix

Both editions include the base applications, Chromium, Python/pip and the
password manager. Standard starts with Home. Workstation has Home and Work.
The reviewed layout shows the IDE and password manager in both Home and Work, and
messaging/mesh client launchers in Work. Container tools and kubectl belong to
Work. Visibility does not copy binaries or replace daemon isolation.

The donor also contains organization-specific messaging/vault/control defaults.
They are not product defaults and must not be transplanted. Full external
versions, checksums and redistribution decisions are resolved as package inputs
before Workstation image acceptance. Its draft plan is not a deployable recipe.

The IDE artifact is deferred until its separately maintained Linux package is
available. Its confirmed Home/Work visibility does not justify a placeholder
executable, a duplicate payload or changing the IDE implementation.
