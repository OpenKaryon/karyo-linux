# Developer Workstation defaults

The public Workstation is a demonstration of building a developer distribution.
It provisions Home and Work through the DE account provisioner. Each desktop
has independent files, application settings, network namespace and DNS. Packages
are installed once in a shared system package database; role-based menus do not
create independent package installations or an executable access boundary.

The additional Debian tools are Git, GCC/G++, Make, CMake, Ninja, GDB, pkg-config,
Python development headers and venv, Git Cola, Meld, SQLite and jq. Git Cola and
Meld are shown in Work; command-line tools can be used in either desktop.
No VPN is selected automatically. Stock VPNs can use the DE's supported private
NetworkManager context or registered desktop worker mechanism.

Personal application sets, third-party service accounts, VPN adapters and
credentials belong to private overlays supplied separately to Builder. The
public edition does not ship them. Existing populated families and subsequent
administrator changes are preserved by initial provisioning.

This recipe change is source-only until new packages and images pass ordinary
acceptance. Previously built image validation is not acceptance of this edition.
