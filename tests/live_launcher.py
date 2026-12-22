# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage the installer component without running its launcher or touching a disk."""
from configparser import ConfigParser
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def check(cmake, build, root):
    subprocess.run([cmake, "--install", build, "--component", "installer", "--prefix", "/usr"],
                   env=dict(os.environ, DESTDIR=str(root)), check=True)
    data = root / "usr/share"
    launcher = data / "karyo/live-desktop/live-install.desktop"
    entry = ConfigParser(interpolation=None)
    entry.optionxform = str
    entry.read(launcher, encoding="utf-8")
    fields = entry["Desktop Entry"]
    if (fields["Type"] != "Application" or fields["Exec"] != "karyo-linux-install"
            or fields["TryExec"] != fields["Exec"] or fields["StartupWMClass"] != "calamares"
            or not fields["Name"] or not fields["Name[ru]"]):
        raise ValueError("Invalid live launcher")
    if not os.access(root / "usr/bin" / fields["TryExec"], os.X_OK):
        raise ValueError("Missing installer command")
    if fields["Icon"] != "/usr/share/karyo-linux/installer/install.svg":
        raise ValueError("Unexpected live icon path")
    icon = root / fields["Icon"].lstrip("/")
    if ET.parse(icon).getroot().tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Missing live SVG")
    if sorted(root.rglob("*.desktop")) != sorted([launcher, data / "applications/calamares.desktop"]):
        raise ValueError("Keep the menu entry and live shortcut separate")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        check(sys.argv[1], sys.argv[2], Path(directory))
