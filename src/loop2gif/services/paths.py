# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Where the app keeps its files."""

from __future__ import annotations

from pathlib import Path

from gi.repository import GLib

APP_DIR_NAME = "loop2gif"


def preferences_path() -> Path:
    return Path(GLib.get_user_config_dir()) / APP_DIR_NAME / "preferences.json"


def history_path() -> Path:
    return Path(GLib.get_user_data_dir()) / APP_DIR_NAME / "history.json"


def cache_dir() -> Path:
    return Path(GLib.get_user_cache_dir())
