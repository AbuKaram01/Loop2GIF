# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Reading the `-progress` output of FFmpeg."""

from __future__ import annotations

MICROSECONDS_PER_SECOND = 1_000_000
MIN_EXPECTED_SECONDS = 0.1
ENCODED_TIME_KEY = "out_time_us"


def parse_encoded_seconds(line: str) -> float | None:
    key, _, value = line.strip().partition("=")
    if key == ENCODED_TIME_KEY and value.isdigit():
        return int(value) / MICROSECONDS_PER_SECOND
    return None


def completion_fraction(encoded_seconds: float, expected_seconds: float) -> float:
    expected = max(expected_seconds, MIN_EXPECTED_SECONDS)
    return min(encoded_seconds / expected, 1.0)
