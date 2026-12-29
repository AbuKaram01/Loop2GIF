# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Reading and writing times such as 90, 1:30 and 0:01:30."""

from __future__ import annotations

import re

from loop2gif.core.translation import translate as _

SECONDS_PER_MINUTE = 60
SECONDS_PER_HOUR = 3600
MAX_PARTS = 3

_WHOLE_NUMBER = re.compile(r"^\d+$")
_DECIMAL_NUMBER = re.compile(r"^\d+(\.\d+)?$")


class TimecodeError(ValueError):
    """The text is not a valid time."""


def parse_timestamp(text: str) -> float:
    parts = text.strip().split(":")
    _require_valid_shape(parts)
    values = [float(part) for part in parts]
    _require_valid_range(values)
    return _to_seconds(values)


def format_duration(seconds: float) -> str:
    hours, rest = divmod(int(seconds), SECONDS_PER_HOUR)
    minutes, secs = divmod(rest, SECONDS_PER_MINUTE)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_timestamp(seconds: float) -> str:
    """Text a user can type back: `1:30` for whole seconds, `12.5` otherwise."""
    if float(seconds).is_integer():
        return format_duration(seconds)
    return f"{seconds:g}"


def _require_valid_shape(parts: list[str]) -> None:
    *leading, last = parts
    leading_ok = all(_WHOLE_NUMBER.match(part) for part in leading)
    if len(parts) > MAX_PARTS or not leading_ok or not _DECIMAL_NUMBER.match(last):
        raise TimecodeError(_("Use seconds, MM:SS or HH:MM:SS"))


def _require_valid_range(values: list[float]) -> None:
    if any(value >= SECONDS_PER_MINUTE for value in values[1:]):
        raise TimecodeError(_("Minutes and seconds must be below 60"))


def _to_seconds(values: list[float]) -> float:
    total = 0.0
    for value in values:
        total = total * SECONDS_PER_MINUTE + value
    return total
