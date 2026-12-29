# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""The list of GIFs the user has created."""

from __future__ import annotations

import uuid
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone, tzinfo
from pathlib import Path
from typing import Any

from loop2gif.core.models import Crop, Settings

MAX_ENTRIES = 200
FORMAT_VERSION = 1


@dataclass(frozen=True)
class HistoryEntry:
    id: str
    created_at: datetime
    settings: Settings
    output_name: str
    output_uri: str
    output_bytes: int

    @classmethod
    def create(
        cls,
        settings: Settings,
        output_name: str,
        output_uri: str,
        output_bytes: int,
        created_at: datetime | None = None,
    ) -> HistoryEntry:
        return cls(
            id=uuid.uuid4().hex,
            created_at=created_at or datetime.now(timezone.utc),
            settings=settings,
            output_name=output_name,
            output_uri=output_uri,
            output_bytes=output_bytes,
        )

    def day(self, tz: tzinfo | None = None) -> date:
        return self.created_at.astimezone(tz).date()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "settings": _settings_to_dict(self.settings),
            "output_name": self.output_name,
            "output_uri": self.output_uri,
            "output_bytes": self.output_bytes,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> HistoryEntry:
        """Raises KeyError, TypeError or ValueError when the data is malformed."""
        created_at = datetime.fromisoformat(data["created_at"])
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        return cls(
            id=str(data["id"]),
            created_at=created_at,
            settings=_settings_from_dict(data["settings"]),
            output_name=str(data["output_name"]),
            output_uri=str(data["output_uri"]),
            output_bytes=int(data["output_bytes"]),
        )


@dataclass(frozen=True)
class DayGroup:
    day: date
    entries: tuple[HistoryEntry, ...]

    def days_ago(self, today: date) -> int:
        return (today - self.day).days


class History:
    """Entries kept newest first, limited to `limit`."""

    def __init__(self, entries: Iterable[HistoryEntry] = (), limit: int = MAX_ENTRIES) -> None:
        self._limit = limit
        self._entries = list(entries)[:limit]

    def __len__(self) -> int:
        return len(self._entries)

    @property
    def entries(self) -> tuple[HistoryEntry, ...]:
        return tuple(self._entries)

    def add(self, entry: HistoryEntry) -> None:
        self._entries.insert(0, entry)
        del self._entries[self._limit :]

    def remove(self, entry_id: str) -> bool:
        kept = [entry for entry in self._entries if entry.id != entry_id]
        removed = len(kept) != len(self._entries)
        self._entries = kept
        return removed

    def clear(self) -> None:
        self._entries.clear()

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": FORMAT_VERSION,
            "entries": [entry.to_dict() for entry in self._entries],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any], limit: int = MAX_ENTRIES) -> History:
        """Load stored data. Malformed entries are skipped."""
        raw_entries = data.get("entries")
        entries = []
        for raw in raw_entries if isinstance(raw_entries, list) else []:
            try:
                entries.append(HistoryEntry.from_dict(raw))
            except (KeyError, TypeError, ValueError):
                continue
        return cls(entries, limit)


def group_by_day(entries: Iterable[HistoryEntry], tz: tzinfo | None = None) -> list[DayGroup]:
    """Group entries that are already newest first. `tz` defaults to the local zone."""
    days: dict[date, list[HistoryEntry]] = {}
    for entry in entries:
        days.setdefault(entry.day(tz), []).append(entry)
    return [DayGroup(day, tuple(group)) for day, group in days.items()]


def _settings_to_dict(settings: Settings) -> dict[str, Any]:
    crop = settings.crop
    return {
        "video": str(settings.video),
        "start_seconds": settings.start_seconds,
        "duration_seconds": settings.duration_seconds,
        "width": settings.width,
        "fps": settings.fps,
        "crop": None if crop is None else [crop.width, crop.height, crop.x, crop.y],
        "bayer_dithering": settings.bayer_dithering,
    }


def _settings_from_dict(data: Mapping[str, Any]) -> Settings:
    raw_crop = data["crop"]
    return Settings(
        video=Path(data["video"]),
        start_seconds=float(data["start_seconds"]),
        duration_seconds=float(data["duration_seconds"]),
        width=int(data["width"]),
        fps=int(data["fps"]),
        crop=None if raw_crop is None else Crop(*(int(value) for value in raw_crop)),
        bayer_dithering=bool(data["bayer_dithering"]),
    )
