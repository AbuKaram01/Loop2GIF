# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Temporary files and the final copy of the GIF."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from gi.repository import Gio, GLib

from loop2gif.services.errors import StorageError
from loop2gif.services.paths import cache_dir

LOG_TAIL_LINES = 6


@dataclass(frozen=True)
class Workspace:
    """Private files of one conversion, kept in the user's cache folder."""

    gif_path: Path
    log_path: Path

    @classmethod
    def create(cls) -> Workspace:
        cache = cache_dir()
        cache.mkdir(parents=True, exist_ok=True)
        name = f"loop2gif-{os.getpid()}"
        return cls(gif_path=cache / f"{name}.gif", log_path=cache / f"{name}.log")

    def remove(self) -> None:
        for path in (self.gif_path, self.log_path):
            path.unlink(missing_ok=True)

    def read_log_tail(self, lines: int = LOG_TAIL_LINES) -> str:
        try:
            text = self.log_path.read_text(errors="replace")
        except OSError:
            return ""
        return "\n".join(text.strip().splitlines()[-lines:])


def save_gif(source: Path, destination: Gio.File) -> int:
    """Copy `source` over `destination` and return its size in bytes."""
    try:
        size = source.stat().st_size
        Gio.File.new_for_path(str(source)).copy(
            destination, Gio.FileCopyFlags.OVERWRITE, None, None, None
        )
    except (OSError, GLib.Error) as error:
        raise StorageError(getattr(error, "message", str(error))) from error
    return size
