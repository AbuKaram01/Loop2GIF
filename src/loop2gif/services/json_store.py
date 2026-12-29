# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Small JSON files that survive crashes and damaged content."""

from __future__ import annotations

import contextlib
import json
import os
from pathlib import Path
from typing import Any

from loop2gif.services.errors import StorageError


class JsonStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def read(self) -> dict[str, Any]:
        """Stored object, or an empty one when the file is missing or damaged."""
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def write(self, data: dict[str, Any]) -> None:
        """Replace the file in one step, so a crash never leaves half a file."""
        temporary = self._path.with_name(self._path.name + ".tmp")
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(temporary, self._path)
        except OSError as error:
            with contextlib.suppress(OSError):
                temporary.unlink(missing_ok=True)
            raise StorageError(str(error)) from error
