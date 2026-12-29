# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest
from dataclasses import replace
from pathlib import Path

from loop2gif.core.models import Crop, Settings, VideoInfo
from loop2gif.core.validation import SettingsError, validate
from tests.support import make_video_file

INFO = VideoInfo(1280, 720, duration_seconds=10)


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self.settings = Settings(make_video_file(self))

    def test_accepts_default_settings(self):
        validate(self.settings, INFO)

    def test_rejects_a_missing_file(self):
        with self.assertRaises(SettingsError):
            validate(Settings(Path("/nonexistent/video.mp4")))

    def test_rejects_values_outside_their_range(self):
        cases = (
            {"duration_seconds": 0},
            {"duration_seconds": 601},
            {"width": 99},
            {"width": 2001},
            {"fps": 0},
            {"fps": 61},
        )
        for change in cases:
            with self.subTest(change=change), self.assertRaises(SettingsError):
                validate(replace(self.settings, **change))

    def test_accepts_values_on_the_range_edges(self):
        validate(replace(self.settings, duration_seconds=1, width=100, fps=1))
        validate(replace(self.settings, duration_seconds=600, width=2000, fps=60))

    def test_rejects_a_negative_start(self):
        with self.assertRaises(SettingsError):
            validate(replace(self.settings, start_seconds=-1))

    def test_rejects_a_start_after_the_end_of_the_video(self):
        with self.assertRaises(SettingsError):
            validate(replace(self.settings, start_seconds=10), INFO)

    def test_rejects_a_crop_outside_the_video(self):
        with self.assertRaises(SettingsError):
            validate(replace(self.settings, crop=Crop(1280, 720, 1, 0)), INFO)

    def test_rejects_an_empty_crop(self):
        with self.assertRaises(SettingsError):
            validate(replace(self.settings, crop=Crop(0, 100, 0, 0)))

    def test_accepts_a_crop_that_fills_the_video(self):
        validate(replace(self.settings, crop=Crop(1280, 720, 0, 0)), INFO)


if __name__ == "__main__":
    unittest.main()
