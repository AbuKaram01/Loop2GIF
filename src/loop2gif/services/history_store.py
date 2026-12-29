# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Loads and saves the conversion history."""

from __future__ import annotations

from pathlib import Path

from loop2gif.core.history import History, HistoryEntry
from loop2gif.services.json_store import JsonStore


class HistoryStore:
    def __init__(self, path: Path) -> None:
        self._store = JsonStore(path)
        self.history = History.from_dict(self._store.read())

    def record(self, entry: HistoryEntry) -> None:
        self.history.add(entry)
        self.save()

    def remove(self, entry_id: str) -> None:
        if self.history.remove(entry_id):
            self.save()

    def clear(self) -> None:
        self.history.clear()
        self.save()

    def save(self) -> None:
        self._store.write(self.history.to_dict())
