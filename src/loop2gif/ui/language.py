# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Text direction for right-to-left languages."""

from __future__ import annotations

from gi.repository import Gtk

from loop2gif.core.languages import Language


def apply_text_direction(language: Language) -> None:
    """Set before widgets are created. Existing windows must be rebuilt."""
    direction = Gtk.TextDirection.RTL if language.right_to_left else Gtk.TextDirection.LTR
    Gtk.Widget.set_default_direction(direction)
