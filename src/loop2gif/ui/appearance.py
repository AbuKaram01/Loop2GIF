# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Applies the chosen color scheme to the whole app."""

from __future__ import annotations

from gi.repository import Adw

from loop2gif.core.appearance import DARK, LIGHT, SYSTEM

_SCHEMES = {
    SYSTEM: Adw.ColorScheme.DEFAULT,
    LIGHT: Adw.ColorScheme.FORCE_LIGHT,
    DARK: Adw.ColorScheme.FORCE_DARK,
}


def apply_color_scheme(color_scheme: str) -> None:
    """Take effect at once in every open window. Unknown values follow the system."""
    scheme = _SCHEMES.get(color_scheme, Adw.ColorScheme.DEFAULT)
    Adw.StyleManager.get_default().set_color_scheme(scheme)
