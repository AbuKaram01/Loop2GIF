# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Helpers shared by the tests."""

import tempfile
import unittest
from pathlib import Path


def make_video_file(test: unittest.TestCase) -> Path:
    """Create an empty file named like a video. It is removed after the test."""
    directory = tempfile.TemporaryDirectory()
    test.addCleanup(directory.cleanup)
    video = Path(directory.name) / "video.mp4"
    video.touch()
    return video
