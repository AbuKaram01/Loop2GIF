# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Checks that settings can be converted."""

from __future__ import annotations

from pathlib import Path

from loop2gif.core.limits import DURATION_SECONDS, FRAMES_PER_SECOND, WIDTH_PIXELS, Limit
from loop2gif.core.models import Crop, Settings, VideoInfo
from loop2gif.core.translation import translate as _


class SettingsError(ValueError):
    """The settings cannot be used. The message is meant for the user."""


def validate(settings: Settings, info: VideoInfo | None = None) -> None:
    _require_video_file(settings.video)
    _require_within(
        _("Duration must be between {minimum} and {maximum} seconds"),
        settings.duration_seconds,
        DURATION_SECONDS,
    )
    _require_within(
        _("Width must be between {minimum} and {maximum} pixels"), settings.width, WIDTH_PIXELS
    )
    _require_within(
        _("Frame rate must be between {minimum} and {maximum} frames per second"),
        settings.fps,
        FRAMES_PER_SECOND,
    )
    _require_start_inside_video(settings.start_seconds, info)
    if settings.crop is not None:
        _require_usable_crop(settings.crop, info)


def _require_video_file(video: Path) -> None:
    if not video.is_file():
        raise SettingsError(_("The video file was not found"))


def _require_within(message: str, value: float, limit: Limit) -> None:
    if not limit.contains(value):
        raise SettingsError(message.format(minimum=limit.minimum, maximum=limit.maximum))


def _require_start_inside_video(start_seconds: float, info: VideoInfo | None) -> None:
    if start_seconds < 0:
        raise SettingsError(_("Start time cannot be negative"))
    if info is not None and info.has_duration and start_seconds >= info.duration_seconds:
        raise SettingsError(_("The start time is past the end of the video"))


def _require_usable_crop(crop: Crop, info: VideoInfo | None) -> None:
    if crop.is_empty:
        raise SettingsError(_("Crop width and height must be greater than zero"))
    if info is not None and not crop.fits_inside(info):
        raise SettingsError(
            _("The crop area is outside the video ({width}×{height})").format(
                width=info.width, height=info.height
            )
        )
