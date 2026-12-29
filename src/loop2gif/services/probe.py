# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Asks ffprobe about a video without blocking the main loop."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path

from gi.repository import Gio, GLib

from loop2gif.core.command import FFPROBE, build_ffprobe_command
from loop2gif.core.models import VideoInfo
from loop2gif.core.probe import parse_probe_output

ProbeCallback = Callable[["VideoInfo | None"], None]
PROBE_FLAGS = Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_SILENCE


def probe_video(video: Path, on_result: ProbeCallback) -> None:
    """Call `on_result` with the video info, or None when it is unavailable."""
    ffprobe = shutil.which(FFPROBE)
    if ffprobe is None:
        on_result(None)
        return
    try:
        process = Gio.Subprocess.new(build_ffprobe_command(video, ffprobe), PROBE_FLAGS)
    except GLib.Error:
        on_result(None)
        return
    process.communicate_utf8_async(None, None, _on_communicated, on_result)


def _on_communicated(
    process: Gio.Subprocess, result: Gio.AsyncResult, on_result: ProbeCallback
) -> None:
    try:
        _ok, stdout, _stderr = process.communicate_utf8_finish(result)
    except GLib.Error:
        on_result(None)
        return
    on_result(parse_probe_output(stdout or ""))
