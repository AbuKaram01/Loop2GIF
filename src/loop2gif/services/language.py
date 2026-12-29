# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Switches the translation that the app uses."""

from __future__ import annotations

import contextlib
import functools
import gettext
import locale
import os
from dataclasses import dataclass
from pathlib import Path

from gi.repository import GLib

from loop2gif.core.languages import ENGLISH, Language, resolve_language
from loop2gif.core.translation import DOMAIN, set_translations

LANGUAGE_VARIABLE = "LANGUAGE"


@dataclass(frozen=True)
class _SystemLocale:
    language_names: list[str]
    language_variable: str | None


@functools.lru_cache(maxsize=1)
def _system_locale() -> _SystemLocale:
    """The system settings, read once before this module changes the environment."""
    return _SystemLocale(list(GLib.get_language_names()), os.environ.get(LANGUAGE_VARIABLE))


def choose_language(preference: str) -> Language:
    return resolve_language(preference, _system_locale().language_names)


def export_to_environment(language: Language) -> None:
    """Ask GTK and libadwaita to use the same language for their own texts."""
    _set_language_variable(language.code)


def restore_system_environment() -> None:
    """Let GTK and libadwaita follow the system language again."""
    _set_language_variable(_system_locale().language_variable)


def _set_language_variable(value: str | None) -> None:
    if value is None:
        os.environ.pop(LANGUAGE_VARIABLE, None)
    else:
        os.environ[LANGUAGE_VARIABLE] = value
    with contextlib.suppress(locale.Error):
        locale.setlocale(locale.LC_ALL, "")  # makes gettext notice the change


def activate(language: Language, localedir: Path | None) -> None:
    set_translations(_load(language, localedir), language.right_to_left)


def _load(language: Language, localedir: Path | None) -> gettext.NullTranslations:
    if language == ENGLISH or localedir is None:
        return gettext.NullTranslations()
    return gettext.translation(
        DOMAIN, localedir=str(localedir), languages=[language.code], fallback=True
    )
