# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Adjustable ranges and their defaults."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Limit:
    minimum: int
    maximum: int
    default: int

    def contains(self, value: float) -> bool:
        return self.minimum <= value <= self.maximum


DURATION_SECONDS = Limit(minimum=1, maximum=600, default=5)
WIDTH_PIXELS = Limit(minimum=100, maximum=2000, default=480)
FRAMES_PER_SECOND = Limit(minimum=1, maximum=60, default=15)
