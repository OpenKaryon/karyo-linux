# Optional developer inputs

The public Workstation developer toolchain comes from Debian. It requires no
private service account or third-party work-client input. The optional IDE is a
separate upstream package input, packaged once and visible in both desktops
when available. Its implementation belongs to its own project.

Builder can consume a separately maintained private recipe overlay. Such an
overlay, its package sources, original license notices and any user configuration
must remain outside this public repository. An overlay does not change the
public developer edition or provide authority to access another desktop.
