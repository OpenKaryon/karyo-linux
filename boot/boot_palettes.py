# SPDX-License-Identifier: GPL-3.0-or-later
"""Finite Plymouth palettes shared by the asset renderer and owner follower."""

ACCENTS = {
    "terracotta": "#c67139",
    "sage": "#7a8a5e",
    "clay": "#8c491a",
    "moss": "#56633f",
    "stone": "#645c50",
    "apricot": "#f6a06b",
}
SCHEMES = {
    "light": {"background": "#f5ead8", "text": "#201e1d"},
    "dark": {"background": "#1d1b17", "text": "#eee7db"},
}


def theme_name(scheme, accent):
    if scheme not in SCHEMES or accent not in ACCENTS:
        raise ValueError("Unknown boot palette")
    return f"karyo-{scheme}-{accent}"


def rgb(color):
    return tuple(int(color[offset:offset + 2], 16) / 255 for offset in (1, 3, 5))


def blend(background, foreground, amount):
    a, b = rgb(background), rgb(foreground)
    return "#" + "".join(f"{round((x * (1 - amount) + y * amount) * 255):02x}"
                           for x, y in zip(a, b))


def all_themes():
    return tuple(theme_name(scheme, accent) for scheme in SCHEMES for accent in ACCENTS)
