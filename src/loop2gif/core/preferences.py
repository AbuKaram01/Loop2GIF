# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""User preferences."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields
from typing import Any

from loop2gif.core import appearance
from loop2gif.core.languages import SYSTEM_DEFAULT

_ALLOWED_VALUES: dict[str, tuple[str, ...]] = {"color_scheme": appearance.COLOR_SCHEMES}


@dataclass
class Preferences:
    language: str = SYSTEM_DEFAULT
    color_scheme: str = appearance.SYSTEM
    keep_history: bool = True
    welcome_seen: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Preferences:
        """Build preferences from stored data. Unknown, mistyped or invalid values are ignored."""
        defaults = cls()
        values = {
            field.name: data[field.name]
            for field in fields(cls)
            if _is_valid(field.name, data.get(field.name), getattr(defaults, field.name))
        }
        return cls(**values)


def _is_valid(name: str, value: object, default: object) -> bool:
    if not isinstance(value, type(default)):
        return False
    allowed = _ALLOWED_VALUES.get(name)
    return allowed is None or value in allowed
