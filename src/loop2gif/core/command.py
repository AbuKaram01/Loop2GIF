# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""FFmpeg and ffprobe command lines. No process is started here."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from loop2gif.core.models import Crop, Settings

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"
OUTPUT_FORMAT = "gif"
BAYER_SCALE = 5
SCALE_FLAGS = "lanczos"
QUIET_OPTIONS = ["-hide_banner", "-nostdin", "-nostats", "-loglevel", "error"]
PROGRESS_OPTIONS = ["-progress", "pipe:1"]
SKIP_NON_VIDEO_OPTIONS = ["-an", "-sn", "-dn"]


def build_filter_graph(settings: Settings) -> str:
    """Single pass: fps, scale, then split into palettegen and paletteuse.

    Nothing is written between the steps and the input is decoded once.
    """
    steps = [_resize_and_palette_steps(settings)]
    if settings.crop is not None:
        steps.insert(0, _crop_step(settings.crop))
    return ",".join(steps)


def build_ffmpeg_command(
    settings: Settings,
    output: Path,
    ffmpeg: str = FFMPEG,
    prefix: Sequence[str] = (),
) -> list[str]:
    """Command that writes the GIF. `prefix` runs before FFmpeg (for example nice)."""
    return [
        *prefix,
        ffmpeg,
        *QUIET_OPTIONS,
        *PROGRESS_OPTIONS,
        *_seek_options(settings.start_seconds),
        "-t",
        _seconds_argument(settings.duration_seconds),
        "-i",
        str(settings.video.absolute()),
        *SKIP_NON_VIDEO_OPTIONS,
        "-vf",
        build_filter_graph(settings),
        "-f",
        OUTPUT_FORMAT,
        "-y",
        str(output),
    ]


def build_ffprobe_command(video: Path, ffprobe: str = FFPROBE) -> list[str]:
    return [
        ffprobe,
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,duration:stream_side_data=rotation:format=duration",
        "-of",
        "json",
        str(video.absolute()),
    ]


def _crop_step(crop: Crop) -> str:
    return f"crop={crop.width}:{crop.height}:{crop.x}:{crop.y}"


def _resize_and_palette_steps(settings: Settings) -> str:
    return (
        f"fps={settings.fps},scale={settings.width}:-1:flags={SCALE_FLAGS},"
        f"split[s0][s1];[s0]palettegen[p];[s1][p]{_palette_use(settings)}"
    )


def _palette_use(settings: Settings) -> str:
    if settings.bayer_dithering:
        return f"paletteuse=dither=bayer:bayer_scale={BAYER_SCALE}"
    return "paletteuse"


def _seek_options(start_seconds: float) -> list[str]:
    """Seek before the input so earlier frames are never decoded."""
    if start_seconds <= 0:
        return []
    return ["-ss", _seconds_argument(start_seconds)]


def _seconds_argument(seconds: float) -> str:
    return f"{seconds:.3f}"
