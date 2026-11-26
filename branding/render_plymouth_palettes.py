#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render prebuilt variants; never read user configuration during packaging."""
from pathlib import Path
import argparse
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "boot"))
from boot_palettes import ACCENTS, SCHEMES, blend, rgb, theme_name


def render(source, destination, logical_prefix, converter):
    templates = {name: (source / "svg" / (name + ".svg")).read_text()
                 for name in ("mark", "wordmark", "progress_track", "progress_fill")}
    script = (source / "plymouth/karyo.script").read_text()
    descriptor = (source / "plymouth/karyo.plymouth.in").read_text()
    for scheme, colors in SCHEMES.items():
        for accent, color in ACCENTS.items():
            name = theme_name(scheme, accent)
            target = destination / name
            target.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix="karyo-palette-") as scratch:
                for asset, template in templates.items():
                    replacements = {
                        "#eee7db": colors["text"],
                        "#7a8a5e": color,
                        "#728157": blend(color, colors["background"], 0.18),
                        "#33402d": blend(colors["background"], colors["text"], 0.18),
                        "#9cac83": color,
                    }
                    for old, new in replacements.items():
                        template = template.replace(old, new)
                    svg = Path(scratch) / (asset + ".svg")
                    svg.write_text(template)
                    subprocess.run([converter, "--output", str(target / (asset + ".png")),
                                    str(svg)], check=True)
            background = ", ".join(f"{channel:.6f}" for channel in rgb(colors["background"]))
            foreground = ", ".join(f"{channel:.6f}" for channel in rgb(colors["text"]))
            themed_script = script.replace("0.067, 0.098, 0.075", background)
            themed_script = themed_script.replace("0.93, 0.91, 0.86", foreground)
            (target / "karyo.script").write_text(themed_script)
            themed_descriptor = descriptor.replace("@CMAKE_INSTALL_FULL_DATADIR@", logical_prefix)
            themed_descriptor = themed_descriptor.replace("/themes/karyo", "/themes/" + name)
            themed_descriptor = themed_descriptor.replace("Name=Karyo Linux", f"Name=Karyo Linux ({scheme}, {accent})")
            (target / (name + ".plymouth")).write_text(themed_descriptor)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--logical-prefix", required=True)
    parser.add_argument("--converter", required=True)
    args = parser.parse_args()
    render(args.source, args.destination, args.logical_prefix, args.converter)
