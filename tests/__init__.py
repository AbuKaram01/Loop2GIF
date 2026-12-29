# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Makes the `loop2gif` package importable from the source tree."""

import sys
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SOURCE_DIR))
