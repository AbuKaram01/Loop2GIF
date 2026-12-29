# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Memory a conversion needs.

`palettegen` must see every frame before `paletteuse` can start, so FFmpeg
holds all frames of the clip. The constants were fitted to measured peaks.
"""

from __future__ import annotations

import math
from collections.abc import Iterable

from loop2gif.core.models import Settings, VideoInfo
from loop2gif.core.units import KIB, MIB

BYTES_PER_PIXEL = 4
FRAME_BUFFER_FACTOR = 1.15
BASE_OVERHEAD_BYTES = 48 * MIB
AVAILABLE_MEMORY_SHARE = 0.5
MEMINFO_PATH = "/proc/meminfo"
MEMINFO_KEY = "MemAvailable:"


def estimate_memory(settings: Settings, info: VideoInfo | None) -> int:
    width, height = settings.output_size(info)
    frames = max(1, math.ceil(settings.clip_seconds(info) * settings.fps))
    buffered = frames * width * height * BYTES_PER_PIXEL * FRAME_BUFFER_FACTOR
    return int(buffered) + BASE_OVERHEAD_BYTES


def read_available_memory() -> int | None:
    try:
        with open(MEMINFO_PATH, encoding="ascii") as meminfo:
            return _find_available(meminfo)
    except (OSError, ValueError):
        return None


def memory_budget() -> int | None:
    """Most memory a job may use, or None when it cannot be known."""
    available = read_available_memory()
    if available is None:
        return None
    return int(available * AVAILABLE_MEMORY_SHARE)


def _find_available(lines: Iterable[str]) -> int | None:
    for line in lines:
        if line.startswith(MEMINFO_KEY):
            return int(line.split()[1]) * KIB
    return None
