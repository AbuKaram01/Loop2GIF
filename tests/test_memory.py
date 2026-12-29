# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest
from pathlib import Path

from loop2gif.core.memory import estimate_memory, memory_budget
from loop2gif.core.models import Crop, Settings, VideoInfo
from loop2gif.core.units import MIB

VIDEO = Path("/videos/clip.mp4")
INFO = VideoInfo(1280, 720, duration_seconds=60)


class EstimateMemoryTests(unittest.TestCase):
    def test_matches_measured_peaks(self):
        # Peak RSS measured with FFmpeg 8.1: 135 MB and 735 MB.
        small = Settings(VIDEO, duration_seconds=10, fps=15, width=480)
        large = Settings(VIDEO, duration_seconds=10, fps=30, width=960)
        self.assertAlmostEqual(estimate_memory(small, INFO) / MIB, 135, delta=20)
        self.assertAlmostEqual(estimate_memory(large, INFO) / MIB, 735, delta=60)

    def test_grows_with_every_dimension(self):
        base = estimate_memory(Settings(VIDEO), INFO)
        for change in ({"duration_seconds": 10}, {"fps": 30}, {"width": 960}):
            with self.subTest(change=change):
                self.assertGreater(estimate_memory(Settings(VIDEO, **change), INFO), base)

    def test_short_video_limits_the_estimate(self):
        short = VideoInfo(1280, 720, duration_seconds=2)
        settings = Settings(VIDEO, duration_seconds=600, fps=30, width=1000)
        self.assertLess(estimate_memory(settings, short), estimate_memory(settings, INFO))

    def test_a_taller_crop_needs_more(self):
        wide = Settings(VIDEO, crop=Crop(800, 200, 0, 0))
        square = Settings(VIDEO, crop=Crop(800, 800, 0, 0))
        self.assertLess(estimate_memory(wide, None), estimate_memory(square, None))


class MemoryBudgetTests(unittest.TestCase):
    def test_is_a_positive_number_or_unknown(self):
        budget = memory_budget()
        self.assertTrue(budget is None or budget > 0)


if __name__ == "__main__":
    unittest.main()
