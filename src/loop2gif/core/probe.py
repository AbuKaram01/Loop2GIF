# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Reading ffprobe output."""

from __future__ import annotations

import json
from typing import Any

from loop2gif.core.models import VideoInfo

QUARTER_TURN_DEGREES = 90
HALF_TURN_DEGREES = 180


def parse_probe_output(text: str) -> VideoInfo | None:
    """Return the video size and length, or None when the output is unusable."""
    try:
        data = json.loads(text)
        stream = data["streams"][0]
        width, height = int(stream["width"]), int(stream["height"])
    except (ValueError, KeyError, IndexError, TypeError):
        return None
    if _is_rotated_sideways(stream):
        width, height = height, width
    return VideoInfo(width, height, _read_duration(data, stream))


def _is_rotated_sideways(stream: dict[str, Any]) -> bool:
    for item in stream.get("side_data_list", []):
        degrees = round(_to_number(item.get("rotation")))
        if degrees % HALF_TURN_DEGREES == QUARTER_TURN_DEGREES:
            return True
    return False


def _read_duration(data: dict[str, Any], stream: dict[str, Any]) -> float:
    stream_duration = _to_number(stream.get("duration"))
    return stream_duration or _to_number(data.get("format", {}).get("duration"))


def _to_number(value: object) -> float:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0.0
