# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Plain data describing a conversion."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from loop2gif.core.limits import DURATION_SECONDS, FRAMES_PER_SECOND, WIDTH_PIXELS

ASSUMED_ASPECT_RATIO = (16, 9)


@dataclass(frozen=True)
class VideoInfo:
    width: int
    height: int
    duration_seconds: float = 0.0

    @property
    def has_duration(self) -> bool:
        return self.duration_seconds > 0


@dataclass(frozen=True)
class Crop:
    width: int
    height: int
    x: int
    y: int

    @property
    def is_empty(self) -> bool:
        return self.width < 1 or self.height < 1

    def fits_inside(self, info: VideoInfo) -> bool:
        return self.x + self.width <= info.width and self.y + self.height <= info.height


@dataclass(frozen=True)
class Settings:
    video: Path
    start_seconds: float = 0.0
    duration_seconds: float = DURATION_SECONDS.default
    width: int = WIDTH_PIXELS.default
    fps: int = FRAMES_PER_SECOND.default
    crop: Crop | None = None
    bayer_dithering: bool = True

    @property
    def default_output_name(self) -> str:
        return f"{self.video.stem}.gif"

    def clip_seconds(self, info: VideoInfo | None) -> float:
        """Length that will really be encoded, limited by the end of the video."""
        if info is None or not info.has_duration:
            return self.duration_seconds
        remaining = max(info.duration_seconds - self.start_seconds, 0.0)
        return min(self.duration_seconds, remaining)

    def output_size(self, info: VideoInfo | None) -> tuple[int, int]:
        source_width, source_height = self._source_size(info)
        height = max(1, round(self.width * source_height / source_width))
        return self.width, height

    def _source_size(self, info: VideoInfo | None) -> tuple[int, int]:
        if self.crop is not None:
            return self.crop.width, self.crop.height
        if info is not None:
            return info.width, info.height
        return ASSUMED_ASPECT_RATIO
