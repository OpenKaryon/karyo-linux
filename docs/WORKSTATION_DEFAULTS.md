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

The editable application-role conffile currently limits the exact inspected
upstream external_provider desktop identity to Work. Shared applications remain installed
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
