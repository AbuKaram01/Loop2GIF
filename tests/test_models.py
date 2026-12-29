# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest
from pathlib import Path

from loop2gif.core.models import Crop, Settings, VideoInfo

VIDEO = Path("/videos/holiday.mp4")


class SettingsTests(unittest.TestCase):
    def test_default_output_name_replaces_the_extension(self):
        self.assertEqual(Settings(VIDEO).default_output_name, "holiday.gif")

    def test_clip_is_limited_by_the_end_of_the_video(self):
        info = VideoInfo(1280, 720, duration_seconds=10)
        self.assertEqual(Settings(VIDEO, start_seconds=8, duration_seconds=5).clip_seconds(info), 2)

    def test_clip_keeps_requested_length_when_video_length_is_unknown(self):
        self.assertEqual(Settings(VIDEO, duration_seconds=7).clip_seconds(None), 7)
        self.assertEqual(Settings(VIDEO, duration_seconds=7).clip_seconds(VideoInfo(1, 1)), 7)

    def test_output_height_follows_the_video_ratio(self):
        info = VideoInfo(1920, 1080)
        self.assertEqual(Settings(VIDEO, width=480).output_size(info), (480, 270))

    def test_output_height_follows_the_crop_when_present(self):
        settings = Settings(VIDEO, width=400, crop=Crop(800, 200, 0, 0))
        self.assertEqual(settings.output_size(VideoInfo(1920, 1080)), (400, 100))

    def test_output_size_assumes_widescreen_without_info(self):
        self.assertEqual(Settings(VIDEO, width=480).output_size(None), (480, 270))


class CropTests(unittest.TestCase):
    def test_fits_inside(self):
        info = VideoInfo(1280, 720)
        self.assertTrue(Crop(1280, 720, 0, 0).fits_inside(info))
        self.assertFalse(Crop(1280, 720, 1, 0).fits_inside(info))

    def test_is_empty(self):
        self.assertTrue(Crop(0, 10, 0, 0).is_empty)
        self.assertFalse(Crop(1, 1, 0, 0).is_empty)


if __name__ == "__main__":
    unittest.main()
