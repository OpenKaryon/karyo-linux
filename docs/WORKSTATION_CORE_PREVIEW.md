# Workstation desktop core preview

images/workstation_core_preview.json uses the same Builder image stage and
live/branded configuration as the ordinary desktop preview. Its 111 direct
selections add initial Home/Work data, the existing managed mesh-client launcher
and exact unchanged upstream CLI/UI inputs. It also selects the accepted palette
payload/policy/follower components. A 55-input signed cohort is required.

The common fresh-image hook acts only when the Workstation defaults package is
installed. It disables the vendor host service before first boot, checks ordinary
autostart links and rejects unexpected preexisting vendor identity/socket state.
It never migrates a populated installed host. Main entry later enables the
existing DE runtime guard before the desktop launches its own managed client.

This limited preview is not the complete Workstation release. Messaging,
container/development tooling, the separately maintained IDE and optional private
overlays remain separate composition inputs. The user deferred IDE integration
until its Linux package is available. No IDE source or private provisioning is
part of this recipe. Initial sessions, graphical application visibility, two
firmware schemes, installation and per-desktop networking remain actual-image
gates; schema acceptance alone proves none of them.

The exact55-input snapshot and111direct selections resolved through genuine
Debian APT to938planned installations with an empty status database. The build
host package state was unchanged. This closes dependency closure for that exact
policy2cohort only; the newer handoff candidate and final edition need their own
selected input records. See VALIDATION_WORKSTATION_CORE_INPUTS.json.
