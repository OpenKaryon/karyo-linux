# Initial Workstation desktops

This optional distro data component extends the ordinary session policy only
after the real live or installed Home account exists. It calls the DE's existing
AccountProvisioner, then marks the new child as Workstation with the managed
external_provider selection. Home and Work use no extra switch password. Names, UIDs,
account databases and credentials are never generated during image assembly.

The root intent prevents duplicate creation on later boots. A populated family,
later account/settings edits or a retained interrupted operation are not silently
replaced. An incomplete operation reports administrator review; the service
drop-in retains a usable Home rather than making the entire login unavailable.
Installing/removing this data component does not create/delete accounts, restart
the display manager, enroll a VPN or migrate an existing host daemon.

The editable application-role conffile limits the exact inspected
upstream external_provider and example_client desktop identities to Work. Shared applications remain installed
once and visible in both roles with separate user data. Additional workstation
inputs must supply their actual desktop identities before extending that file.
The separately maintained IDE is deferred until its Linux package is available;
the confirmed edition intent remains visibility in both Home and Work.

Before the first boot of a fresh image, assembly must disable the vendor external_provider
host service created by its maintainer script. Once runtime entry enables the
DE policy, its existing native host guard blocks that unit. This initial image
step is not an authorized migration of populated installed systems.

Component layout alone does not prove actual first login, switching, application
visibility or network isolation on a Workstation image. Those remain separate
native and final-image acceptance observations.

## Container tools and upstream updates

The second defaults revision includes the original Docker engine/CLI/rootless
extras, Compose/Buildx, example_client and kubectl inputs. Public upstream keys are
installed with separate Signed-By sources, so updates use native APT without
reinstalling an ISO. There is no organization URL, kubeconfig or login seed.

Work's ordinary XDG first-login entry calls the unmodified upstream
`dockerd-rootless-setuptool.sh install` as that Work user. The DE's existing role
metadata selects Work, and its native scoped user manager supplies the network
and service lifetime. The helper does not create namespaces, invoke sudo,
enable lingering or grant membership in the host docker group. It uses neither
`--force` nor `--skip-iptables`. The vendor unit and rootless CLI context are
created once; later user context choices are retained. Existing Docker state,
explicit Docker environment overrides or an incomplete first setup are left
for ordinary manual configuration rather than silently replaced or retried.
The user's local state directory records the decision and setup log.

The editable `/etc/karyo/workstation-rootless` marker gates the native host
docker.service, docker.socket and containerd.service through Unit conditions.
Package installation restarts none of them and migrates no running host daemon.
Fresh image assembly separately disables their vendor activation links before
the first boot. Removing the marker is an explicit administrator decision to
allow rootful host operation, which can affect desktop network independence.
The package never deletes container data on removal.

Policy tests cover preserving existing contexts, first successful setup and
retained partial failure. Final installed observations now separately record
actual rootless payloads, private networking and ordinary reboot preservation
in VALIDATION_WORKSTATION12_INITIAL_INSTALL.json,
VALIDATION_WORKSTATION_NETWORK_IMAGE12.json and
VALIDATION_WORKSTATION12_UEFI_REBOOT.json. Static package selection or a policy
fixture alone still does not close another image's runtime gates.
