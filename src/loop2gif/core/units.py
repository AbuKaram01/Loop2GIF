# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Human-readable sizes."""

from __future__ import annotations

KIB = 1024
MIB = KIB * 1024
GIB = MIB * 1024
SHORT_VALUE_LIMIT = 10


def format_size(size_bytes: float) -> str:
    if size_bytes < KIB:
        return f"{size_bytes:.0f} B"
    if size_bytes < MIB:
        return _scaled(size_bytes, KIB, "KB")
    if size_bytes < GIB:
        return _scaled(size_bytes, MIB, "MB")
    return f"{size_bytes / GIB:.1f} GB"


def _scaled(size_bytes: float, unit: int, label: str) -> str:
    value = size_bytes / unit
    digits = 1 if value < SHORT_VALUE_LIMIT else 0
    return f"{value:.{digits}f} {label}"
