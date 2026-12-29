# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Runs FFmpeg as a child process on the GLib main loop (no threads)."""

from __future__ import annotations

import contextlib
import shutil
import signal
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto

from gi.repository import Gio, GLib

from loop2gif.core.command import FFMPEG, build_ffmpeg_command
from loop2gif.core.models import Settings
from loop2gif.core.progress import completion_fraction, parse_encoded_seconds
from loop2gif.core.translation import mark as N_
from loop2gif.core.translation import translate as _
from loop2gif.services.storage import Workspace, save_gif

NICE = "nice"
NICE_LEVEL = 10
FFMPEG_MISSING = N_("FFmpeg was not found. Install it and make sure it is on PATH.")
FFMPEG_FAILED = N_("FFmpeg failed.")


class Outcome(Enum):
    SUCCEEDED = auto()
    CANCELLED = auto()
    FAILED = auto()


@dataclass(frozen=True)
class JobResult:
    outcome: Outcome
    error_text: str = ""


class ConversionError(Exception):
    """FFmpeg could not be started. The message is meant for the user."""


class ConversionJob:
    """One conversion. Call `start`, then `save_to` when it succeeded."""

    def __init__(
        self,
        settings: Settings,
        clip_seconds: float,
        on_progress: Callable[[float], None],
        on_finished: Callable[[JobResult], None],
    ) -> None:
        self._settings = settings
        self._clip_seconds = clip_seconds
        self._on_progress = on_progress
        self._on_finished = on_finished
        self._workspace = Workspace.create()
        self._process: Gio.Subprocess | None = None
        self._cancelled = False
        self._abandoned = False

    @property
    def is_running(self) -> bool:
        return self._process is not None

    def start(self) -> None:
        ffmpeg = shutil.which(FFMPEG)
        if ffmpeg is None:
            raise ConversionError(_(FFMPEG_MISSING))
        command = build_ffmpeg_command(
            self._settings, self._workspace.gif_path, ffmpeg, _low_priority_prefix()
        )
        self._process = self._spawn(command)
        self._read_progress(Gio.DataInputStream.new(self._process.get_stdout_pipe()))
        self._process.wait_async(None, self._on_exited)

    def cancel(self) -> None:
        if self._process is not None:
            self._cancelled = True
            self._process.send_signal(signal.SIGTERM)

    def abandon(self) -> None:
        """Stop at once and report nothing. Used when the window closes."""
        self._abandoned = True
        if self._process is not None:
            self._process.force_exit()
        self._remove_files()

    def save_to(self, destination: Gio.File) -> int:
        """Copy the finished GIF to `destination`. Temporary files are always removed."""
        try:
            return save_gif(self._workspace.gif_path, destination)
        finally:
            self._remove_files()

    def _spawn(self, command: list[str]) -> Gio.Subprocess:
        launcher = Gio.SubprocessLauncher.new(Gio.SubprocessFlags.STDOUT_PIPE)
        launcher.set_stderr_file_path(str(self._workspace.log_path))
        try:
            return launcher.spawnv(command)
        except GLib.Error as error:
            self._remove_files()
            raise ConversionError(error.message) from error

    def _read_progress(self, stream: Gio.DataInputStream) -> None:
        stream.read_line_async(GLib.PRIORITY_DEFAULT, None, self._on_progress_line)

    def _on_progress_line(self, stream: Gio.DataInputStream, result: Gio.AsyncResult) -> None:
        try:
            line, _length = stream.read_line_finish_utf8(result)
        except GLib.Error:
            return
        if line is None:
            return
        encoded_seconds = parse_encoded_seconds(line)
        if encoded_seconds is not None:
            self._on_progress(completion_fraction(encoded_seconds, self._clip_seconds))
        self._read_progress(stream)

    def _on_exited(self, process: Gio.Subprocess, result: Gio.AsyncResult) -> None:
        with contextlib.suppress(GLib.Error):
            process.wait_finish(result)
        self._process = None
        if not self._abandoned:
            self._on_finished(self._result_for(process))

    def _result_for(self, process: Gio.Subprocess) -> JobResult:
        if self._cancelled:
            self._remove_files()
            return JobResult(Outcome.CANCELLED)
        if process.get_successful():
            return JobResult(Outcome.SUCCEEDED)
        error_text = self._workspace.read_log_tail()
        self._remove_files()
        return JobResult(Outcome.FAILED, error_text or _(FFMPEG_FAILED))

    def _remove_files(self) -> None:
        self._workspace.remove()


def _low_priority_prefix() -> list[str]:
    nice = shutil.which(NICE)
    return [nice, "-n", str(NICE_LEVEL)] if nice else []
