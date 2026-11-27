# Intermediate Workstation observations

The image6 Workstation ISO built successfully and passed its offline package,
signed archive and source-mapping inspection: 1,207 package/architecture
identities and 683 Debian source identities, with no unresolved mappings.
The exact artifact and the deliberately limited observations are recorded in
`VALIDATION_WORKSTATION_IMAGE6.json`.

Its actual no-NIC UEFI cold live boot failed before the display manager.
Runtime preparation used the same ten-second command wait as short network
operations, although the networking service completed just after that wait.
The DE now separates bounded activation waiting from ordinary command limits.
A controlled native delayed-unit fixture confirms that distinction; it does
not replace cold graphical testing of the newly built ISO. Image6 is not an
accepted Workstation release.

A separate earlier Workstation installation received the current signed
image7 package cohort through ordinary APT, without reinstalling or removing
packages. Both account database rows, managed profiles, user notes and an
administrator conffile change survived. After a normal reboot, a new boot ID,
ordinary Home login, Work switching, application menu and terminal were
observed. The controller was active and both real user sessions resolved a
public Debian hostname from different network namespaces in the same boot.

That installed upgrade validates preservation and basic session behavior.
It does not establish concurrent VPN payloads, browser authentication,
physical network changes or acceptance of a clean final Workstation ISO.
The earlier installation and the failed image6 cold boot are separate cases;
their results must not be merged into a successful end-to-end image claim.
