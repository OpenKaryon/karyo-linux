# SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.24)
project(KaryoLinux VERSION 0.1.0 LANGUAGES NONE)
include(GNUInstallDirs)
option(BUILD_TESTING "Run distribution policy checks" ON)
install(PROGRAMS platform/karyo-linux-owner DESTINATION ${CMAKE_INSTALL_SBINDIR} COMPONENT session-policy)
install(FILES platform/owner_policy.py DESTINATION lib/karyo-linux COMPONENT session-policy)
install(FILES platform/karyo-linux-prepare.service DESTINATION lib/systemd/system COMPONENT session-policy)
install(FILES platform/lightdm.conf DESTINATION lib/systemd/system/lightdm.service.d RENAME 30-karyo-linux.conf COMPONENT session-policy)
if(BUILD_TESTING)
  enable_testing()
  find_package(Python3 3.12 REQUIRED COMPONENTS Interpreter)
  add_test(NAME distro-owner-policy COMMAND ${Python3_EXECUTABLE} -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_owner_policy.py)
  add_test(NAME distro-installer-target COMMAND ${Python3_EXECUTABLE} -B -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -p test_installer_target.py)
  set_tests_properties(distro-owner-policy PROPERTIES ENVIRONMENT "PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}/platform")
endif()

# Separate installer payload. Installing it performs no disk operation.
install(DIRECTORY installer/modules/karyo_target DESTINATION lib/calamares/modules COMPONENT installer)
install(DIRECTORY installer/config/ DESTINATION ${CMAKE_INSTALL_DATADIR}/karyo-linux/installer COMPONENT installer)
install(PROGRAMS installer/karyo-linux-install DESTINATION ${CMAKE_INSTALL_BINDIR} COMPONENT installer)
install(FILES installer/karyo-install.desktop DESTINATION ${CMAKE_INSTALL_DATADIR}/applications COMPONENT installer)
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
