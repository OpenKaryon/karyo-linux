# SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.24)
project(KaryoLinux VERSION 0.1.0 LANGUAGES NONE)
set(CMAKE_INSTALL_LIBDIR lib CACHE PATH "Library data directory")
include(GNUInstallDirs)
option(BUILD_TESTING "Run distribution policy checks" ON)
install(PROGRAMS platform/karyo-linux-owner DESTINATION ${CMAKE_INSTALL_SBINDIR} COMPONENT session-policy)
install(FILES platform/karyo-lightdm DESTINATION lib/pam.d COMPONENT session-policy)
install(FILES platform/40-karyo-greeter.conf platform/40-karyo-wallet.conf DESTINATION share/lightdm/lightdm.conf.d COMPONENT session-policy)
install(PROGRAMS platform/home-wallet DESTINATION libexec/karyo-linux COMPONENT session-policy)
install(FILES platform/owner_policy.py DESTINATION lib/karyo-linux COMPONENT session-policy)
install(FILES platform/karyo-linux-prepare.service DESTINATION lib/systemd/system COMPONENT session-policy)
install(FILES platform/lightdm.conf DESTINATION lib/systemd/system/lightdm.service.d RENAME 30-karyo-linux.conf COMPONENT session-policy)
if(BUILD_TESTING)
  enable_testing()
  find_package(Python3 3.12 REQUIRED COMPONENTS Interpreter)
  add_test(NAME distro-home-wallet COMMAND ${Python3_EXECUTABLE} -B
      ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_wallet.py)
  add_test(NAME distro-owner-policy COMMAND ${Python3_EXECUTABLE} -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_owner_policy.py)
  add_test(NAME distro-installer-target COMMAND ${Python3_EXECUTABLE} -B -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_installer_target.py)
  add_test(NAME distro-live-launcher COMMAND ${Python3_EXECUTABLE} -B
      ${CMAKE_CURRENT_SOURCE_DIR}/tests/live_launcher.py ${CMAKE_COMMAND} ${CMAKE_CURRENT_BINARY_DIR})
  add_test(NAME distro-boot-palettes COMMAND ${Python3_EXECUTABLE} -B -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_boot_palettes.py)
  add_test(NAME distro-boot-palette-policy COMMAND ${Python3_EXECUTABLE} -B -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_boot_palette_policy.py)
  add_test(NAME distro-hardware-media COMMAND /bin/sh
      ${CMAKE_CURRENT_SOURCE_DIR}/tests/hardware-media.sh)
  set_tests_properties(distro-owner-policy PROPERTIES ENVIRONMENT "PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}/platform")
endif()

# Separate installer payload. Installing it performs no disk operation.
install(DIRECTORY installer/modules/karyo_ext4 installer/modules/karyo_disk_policy installer/modules/karyo_target installer/modules/karyo_grub_platform DESTINATION lib/calamares/modules COMPONENT installer)
install(DIRECTORY installer/config/ DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo-linux/installer COMPONENT installer)
# --config selects the entire Calamares application data directory. Reuse its
# packaged QML modules without copying or overriding the upstream payload.
file(CREATE_LINK "/usr/share/calamares/qml" "${CMAKE_CURRENT_BINARY_DIR}/calamares-qml" SYMBOLIC)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/calamares-qml"
    DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo-linux/installer RENAME qml COMPONENT installer)
install(PROGRAMS installer/karyo-linux-install DESTINATION ${CMAKE_INSTALL_BINDIR} COMPONENT installer)
install(PROGRAMS installer/karyo-grub-install DESTINATION libexec/karyo-linux
    RENAME grub-install COMPONENT installer)
install(FILES installer/karyo-install.desktop DESTINATION ${CMAKE_INSTALL_DATADIR}/applications
    RENAME calamares.desktop COMPONENT installer)
install(FILES installer/live-install.desktop DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo/live-desktop COMPONENT installer)
install(FILES installer/install.svg DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo-linux/installer COMPONENT installer)
install(FILES LICENSE docs/OWNER_POLICY.md DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-session-policy COMPONENT session-policy)
install(FILES LICENSE docs/INSTALLER_PREVIEW.md DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-installer COMPONENT installer)


# Recommended policy stays below explicit user preferences. Initial preferences
# affect only a new profile and do not replace Chromium's package-owned seed.
install(FILES browser/initial_preferences.json DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/chromium
    RENAME initial_preferences COMPONENT browser-defaults)
install(FILES browser/recommended.json DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/chromium/policies/recommended
    RENAME 60-karyo.json COMPONENT browser-defaults)
install(FILES LICENSE docs/BROWSER_DEFAULTS.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-browser-defaults COMPONENT browser-defaults)


# Rendering runs only when this install component is selected; other distro
# data packages keep using their existing SDK without an SVG tool dependency.
find_program(RSVG_CONVERT rsvg-convert)
find_package(Python3 3.12 QUIET COMPONENTS Interpreter)
configure_file(branding/render_boot_assets.cmake.in render_boot_assets.cmake @ONLY)
configure_file(branding/plymouth/karyo.plymouth.in karyo.plymouth @ONLY)
install(SCRIPT ${CMAKE_CURRENT_BINARY_DIR}/render_boot_assets.cmake COMPONENT boot-artwork)
install(FILES branding/grub/theme.txt DESTINATION ${CMAKE_INSTALL_DATADIR}/grub/themes/karyo COMPONENT boot-artwork)
install(FILES branding/plymouth/karyo.script ${CMAKE_CURRENT_BINARY_DIR}/karyo.plymouth
    DESTINATION ${CMAKE_INSTALL_DATADIR}/plymouth/themes/karyo COMPONENT boot-artwork)
install(DIRECTORY branding/svg DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-artwork COMPONENT boot-artwork)
install(FILES LICENSE docs/BOOT_ARTWORK.md DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-artwork COMPONENT boot-artwork)

# Boot selection remains a separate optional component from rendered artwork.
install(PROGRAMS boot/karyo-linux-boot-policy DESTINATION ${CMAKE_INSTALL_SBINDIR} COMPONENT boot-policy)
install(FILES boot/grub_defaults.cfg DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo-linux/boot COMPONENT boot-policy)
install(FILES boot/karyo_boot_defaults DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/default RENAME karyo-boot COMPONENT boot-policy)
install(FILES boot/grub_wrapper.cfg DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/default/grub.d RENAME 60_karyo.cfg COMPONENT boot-policy)
install(FILES LICENSE docs/BOOT_POLICY.md DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-policy COMPONENT boot-policy)

# Native data defaults use ordinary dpkg conffiles and restart no services.
install(FILES platform/compositor.pref DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/apt/preferences.d
    RENAME 60-karyo-compositor.pref COMPONENT system-defaults)
install(FILES platform/network_manager.conf DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/NetworkManager/conf.d
    RENAME 20-karyo-resolver.conf COMPONENT system-defaults)
install(FILES LICENSE docs/SYSTEM_DEFAULTS.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-system-defaults COMPONENT system-defaults)

install(FILES branding/render_plymouth_palettes.py
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-artwork/source/branding COMPONENT boot-artwork)
install(FILES boot/boot_palettes.py
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-artwork/source/boot COMPONENT boot-artwork)

install(DIRECTORY branding/svg branding/plymouth
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-artwork/source/branding COMPONENT boot-artwork)

install(PROGRAMS boot/karyo-linux-boot-palette DESTINATION ${CMAKE_INSTALL_SBINDIR} COMPONENT boot-palette)
install(FILES boot/boot_palette_reader.py boot/boot_palette_sync.py boot/boot_palettes.py
    DESTINATION lib/karyo-linux COMPONENT boot-palette)
install(FILES boot/karyo-boot-palette.service boot/karyo-boot-palette.timer
    DESTINATION lib/systemd/system COMPONENT boot-palette)
install(FILES LICENSE docs/BOOT_PALETTE.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-boot-palette COMPONENT boot-palette)

# Runs only at live/installed entry after the real initial account exists.
install(PROGRAMS platform/karyo-linux-workstation DESTINATION ${CMAKE_INSTALL_SBINDIR} COMPONENT workstation-defaults)
install(FILES platform/workstation_defaults.py DESTINATION lib/karyo-linux COMPONENT workstation-defaults)
foreach(unit karyo-linux-prepare.service karyo-live-prepare.service)
  install(FILES platform/workstation_prepare.conf DESTINATION lib/systemd/system/${unit}.d
      RENAME 40-workstation.conf COMPONENT workstation-defaults)
endforeach()
install(FILES platform/workstation_roles.json DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/karyo
    RENAME application-roles.json COMPONENT workstation-defaults)
install(FILES LICENSE docs/WORKSTATION_DEFAULTS.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-workstation-defaults COMPONENT workstation-defaults)

# Native initramfs/systemd startup options, without a Plymouth engine patch.
install(PROGRAMS boot/plymouth_handoff_hook DESTINATION ${CMAKE_INSTALL_DATADIR}/initramfs-tools/hooks
    RENAME karyo-plymouth-handoff COMPONENT boot-policy)
install(FILES boot/plymouth_start.conf DESTINATION lib/systemd/system/plymouth-start.service.d
    RENAME 50-karyo-handoff.conf COMPONENT boot-policy)

# Own vendor defaults leave /etc overrides and live-build's temporary diversion alone.
install(FILES identity/os_release DESTINATION lib
    RENAME os-release COMPONENT release-identity)
install(FILES LICENSE docs/RELEASE_IDENTITY.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-release COMPONENT release-identity)

# Presets are ordinary metapackages. Native APT owns planning and dependencies.
foreach(preset everyday development science_data ml_ai bioinformatics)
  string(REPLACE "_" "-" preset_binary "${preset}")
  install(FILES presets/${preset}.json DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo-linux/presets
      COMPONENT preset-${preset})
  install(FILES LICENSE docs/PRESETS.md DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-preset-${preset_binary}
      COMPONENT preset-${preset})
endforeach()


# Keep exact engine architectures together through ordinary APT dependency rules.
install(FILES LICENSE docs/FROZEN_COMPATIBILITY.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-win32-runtime COMPONENT win32-runtime-policy)

install(PROGRAMS installer/karyo-grub-platform DESTINATION libexec/karyo-linux
    RENAME grub-platform COMPONENT installer)
if(BUILD_TESTING)
  add_test(NAME distro-grub-platform COMMAND ${Python3_EXECUTABLE} -B -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_grub_platform.py)
endif()

# Public trust material only; enabling the development source is an explicit
# operator action. Installing this package changes no sources or services.
install(FILES archive/karyo-archive-keyring.gpg archive/karyo-archive-keyring.asc
    DESTINATION ${CMAKE_INSTALL_DATADIR}/keyrings COMPONENT archive-keyring)
install(FILES archive/karyo.sources
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-archive-keyring/examples COMPONENT archive-keyring)
install(FILES LICENSE docs/ARCHIVE_SIGNING_IDENTITY.md docs/APT_KEY_OPERATIONS.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-archive-keyring COMPONENT archive-keyring)

# Image composition opts into the public archive through a separate conffile
# package. Installing the public keyring alone remains an opt-in operation.
install(FILES archive/karyo.sources DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/apt/sources.list.d
    COMPONENT archive-source)
install(FILES LICENSE docs/APT_CHANNEL.md docs/ARCHIVE_SIGNING_IDENTITY.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-archive COMPONENT archive-source)

# Only generated root-owned plans activate this optional generic frontend.
install(PROGRAMS platform/karyo-linux-composition DESTINATION ${CMAKE_INSTALL_SBINDIR} COMPONENT composition)
install(FILES platform/composition_runtime.py platform/composition_files.py platform/composition_policy.py platform/composition_system.py
    DESTINATION lib/karyo-linux COMPONENT composition)
install(PROGRAMS platform/karyo-workstation-containers DESTINATION ${CMAKE_INSTALL_BINDIR} COMPONENT composition)
install(FILES platform/rootless_setup.py DESTINATION lib/karyo-linux COMPONENT composition)
install(FILES platform/karyo-workstation-containers.desktop DESTINATION ${CMAKE_INSTALL_SYSCONFDIR}/xdg/autostart COMPONENT composition)
install(FILES platform/composition_prepare.conf DESTINATION lib/systemd/system/karyo-linux-prepare.service.d
    RENAME 30-composition.conf COMPONENT composition)
install(FILES LICENSE docs/COMPOSITION.md
    DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/karyo-linux-composition COMPONENT composition)
if(BUILD_TESTING)
  add_test(NAME distro-composition COMMAND ${Python3_EXECUTABLE} -B -m unittest discover
      -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_composition.py)
  add_test(NAME distro-workstation-defaults COMMAND ${Python3_EXECUTABLE} -B -m unittest discover
      -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_workstation_defaults.py)
  add_test(NAME distro-rootless-setup COMMAND ${Python3_EXECUTABLE} -B -m unittest discover
      -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_rootless_setup.py)
  add_test(NAME distro-terminal-defaults COMMAND ${Python3_EXECUTABLE} -B -m unittest discover
      -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_terminal_defaults.py)
endif()
