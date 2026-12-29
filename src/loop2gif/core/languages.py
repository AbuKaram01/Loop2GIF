# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Languages the interface is translated into."""

from __future__ import annotations

from dataclasses import dataclass

SYSTEM_DEFAULT = "system"


@dataclass(frozen=True)
class Language:
    code: str
    native_name: str
    right_to_left: bool = False


ENGLISH = Language("en", "English")

LANGUAGES = (
    ENGLISH,
    Language("ar", "العربية", right_to_left=True),
    Language("de", "Deutsch"),
    Language("es", "Español"),
    Language("fa", "فارسی", right_to_left=True),
    Language("fr", "Français"),
    Language("he", "עברית", right_to_left=True),
    Language("hi", "हिन्दी"),
    Language("id", "Bahasa Indonesia"),
    Language("it", "Italiano"),
    Language("ja", "日本語"),
    Language("ko", "한국어"),
    Language("nl", "Nederlands"),
    Language("pl", "Polski"),
    Language("pt_BR", "Português (Brasil)"),
    Language("ru", "Русский"),
    Language("tr", "Türkçe"),
    Language("uk", "Українська"),
    Language("vi", "Tiếng Việt"),
    Language("zh_CN", "简体中文"),
)

_BASE_ALIASES = {"pt": "pt_BR", "zh": "zh_CN", "iw": "he"}


def find_language(code: str) -> Language | None:
    return next((language for language in LANGUAGES if language.code == code), None)


def resolve_language(preference: str, system_names: list[str]) -> Language:
    """The language to use: the chosen one, else the first system language we support."""
    chosen = find_language(preference)
    if chosen is not None:
        return chosen
    for name in system_names:
        matched = _match_system_name(name)
        if matched is not None:
            return matched
    return ENGLISH


def _match_system_name(name: str) -> Language | None:
    code = name.split(".")[0].split("@")[0]
    base = code.split("_")[0]
    candidates = (code, _BASE_ALIASES.get(base, base))
    return next((found for found in map(find_language, candidates) if found), None)
