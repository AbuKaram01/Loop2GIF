# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Loads and saves the preferences."""

from __future__ import annotations

from pathlib import Path

from loop2gif.core.preferences import Preferences
from loop2gif.services.json_store import JsonStore


class PreferencesStore:
    def __init__(self, path: Path) -> None:
        self._store = JsonStore(path)
        self.preferences = Preferences.from_dict(self._store.read())

    def save(self) -> None:
        self._store.write(self.preferences.to_dict())
