# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Message translation.

Import the helpers as `_` and `N_`:

    from loop2gif.core.translation import mark as N_
    from loop2gif.core.translation import translate as _

`N_` tags a constant so it is extracted but translated later, when it is used.
"""

from __future__ import annotations

import gettext

DOMAIN = "loop2gif"
LEFT_TO_RIGHT_ISOLATE = "\u2066"
POP_DIRECTIONAL_ISOLATE = "\u2069"
RIGHT_TO_LEFT_MARK = "\u200f"

_active: gettext.NullTranslations = gettext.NullTranslations()
_right_to_left = False


def set_translations(translations: gettext.NullTranslations, right_to_left: bool = False) -> None:
    global _active, _right_to_left
    _active = translations
    _right_to_left = right_to_left


def translate(message: str) -> str:
    return _active.gettext(message)


def mark(message: str) -> str:
    return message


def isolate_ltr(text: str) -> str:
    """Keep text such as "63 MB" in reading order when it sits inside right-to-left text."""
    if not _right_to_left:
        return text
    return f"{LEFT_TO_RIGHT_ISOLATE}{text}{POP_DIRECTIONAL_ISOLATE}"


def align_to_language(text: str) -> str:
    """Make a line start on the language's side even when it begins with Latin text."""
    if not _right_to_left:
        return text
    return f"{RIGHT_TO_LEFT_MARK}{text}"
