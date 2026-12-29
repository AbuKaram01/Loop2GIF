# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""The page that holds every conversion setting."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from gi.repository import Adw, GLib, Gtk

from loop2gif.core.limits import DURATION_SECONDS, FRAMES_PER_SECOND, WIDTH_PIXELS
from loop2gif.core.models import Crop, Settings, VideoInfo
from loop2gif.core.timecode import (
    TimecodeError,
    format_duration,
    format_timestamp,
    parse_timestamp,
)
from loop2gif.core.translation import mark as N_
from loop2gif.core.translation import translate as _
from loop2gif.ui.widgets import SpinRow, limit_row

NO_VIDEO_TEXT = N_("Drop a file here or choose one")
START_TITLE = N_("Start (seconds, MM:SS or HH:MM:SS)")
START_DEFAULT = "0:00"
WIDTH_STEP = 10
ERROR_CLASS = "error"
CROP_MAX_PIXELS = 16384
CROP_FIELDS = (
    (N_("Width"), 1280, 1),
    (N_("Height"), 720, 1),
    (N_("X offset"), 0, 0),
    (N_("Y offset"), 0, 0),
)


class SettingsForm(Adw.PreferencesPage):
    __gtype_name__ = "Loop2GifSettingsForm"

    def __init__(self, on_choose_video: Callable[[], None], on_changed: Callable[[], None]) -> None:
        super().__init__()
        self._on_changed = on_changed
        self._video_row = self._add_video_group(on_choose_video)
        self._start_row, self._duration_row = self._add_clip_group()
        self._width_row, self._fps_row, self._dithering = self._add_output_group()
        self._crop_expander, self._crop_rows = self._add_crop_group()
        self._connect_change_signals()

    def read_settings(self, video: Path) -> Settings:
        """Settings from the form. Raises ValueError when the start time is invalid."""
        try:
            start_seconds = parse_timestamp(self._start_row.get_text())
        except TimecodeError:
            self._start_row.add_css_class(ERROR_CLASS)
            raise
        return self._collect(video, start_seconds)

    def read_settings_for_estimate(self, video: Path) -> Settings:
        """Like `read_settings`, but an invalid start time counts as zero."""
        try:
            start_seconds = parse_timestamp(self._start_row.get_text())
        except TimecodeError:
            start_seconds = 0.0
        return self._collect(video, start_seconds)

    def show_video(self, video: Path, info: VideoInfo | None) -> None:
        details = [video.name]
        if info is not None:
            details.append(f"{info.width}×{info.height}")
            if info.has_duration:
                details.append(format_duration(info.duration_seconds))
            self._limit_crop_to(info)
        self._video_row.set_subtitle(GLib.markup_escape_text(" · ".join(details)))

    def apply_settings(self, settings: Settings) -> None:
        """Fill the form from `settings`, for example from a history entry."""
        self._start_row.set_text(format_timestamp(settings.start_seconds))
        self._duration_row.number = int(settings.duration_seconds)
        self._width_row.number = settings.width
        self._fps_row.number = settings.fps
        self._dithering.set_active(settings.bayer_dithering)
        self._apply_crop(settings.crop)

    def _apply_crop(self, crop: Crop | None) -> None:
        self._crop_expander.set_enable_expansion(crop is not None)
        if crop is not None:
            for row, value in zip(self._crop_rows, (crop.width, crop.height, crop.x, crop.y)):
                row.number = value

    def _collect(self, video: Path, start_seconds: float) -> Settings:
        crop = None
        if self._crop_expander.get_enable_expansion():
            crop = Crop(*(row.number for row in self._crop_rows))
        return Settings(
            video=video,
            start_seconds=start_seconds,
            duration_seconds=self._duration_row.number,
            width=self._width_row.number,
            fps=self._fps_row.number,
            crop=crop,
            bayer_dithering=self._dithering.get_active(),
        )

    def _limit_crop_to(self, info: VideoInfo) -> None:
        maximums = (info.width, info.height, info.width - 1, info.height - 1)
        values = (info.width, info.height, 0, 0)
        for row, maximum, value in zip(self._crop_rows, maximums, values):
            row.set_maximum(maximum)
            row.number = value

    def _add_video_group(self, on_choose_video: Callable[[], None]) -> Adw.ActionRow:
        row = Adw.ActionRow(title=_("Video"), subtitle=_(NO_VIDEO_TEXT))
        button = Gtk.Button(label=_("Choose…"), valign=Gtk.Align.CENTER)
        button.connect("clicked", lambda *_args: on_choose_video())
        row.add_suffix(button)
        row.set_activatable_widget(button)
        self._add_group(None, [row])
        return row

    def _add_clip_group(self) -> tuple[Adw.EntryRow, SpinRow]:
        start_row = Adw.EntryRow(title=_(START_TITLE), text=START_DEFAULT)
        duration_row = limit_row(_("Duration"), _("Seconds"), DURATION_SECONDS)
        self._add_group(_("Clip"), [start_row, duration_row])
        return start_row, duration_row

    def _add_output_group(self) -> tuple[SpinRow, SpinRow, Gtk.Switch]:
        width_row = limit_row(_("Width"), _("Pixels"), WIDTH_PIXELS, step=WIDTH_STEP)
        fps_row = limit_row(_("Frame rate"), _("Frames per second"), FRAMES_PER_SECOND)
        dithering = Gtk.Switch(active=True, valign=Gtk.Align.CENTER)
        dithering_row = Adw.ActionRow(
            title=_("Bayer dithering"), subtitle=_("Faster to encode, smaller files")
        )
        dithering_row.add_suffix(dithering)
        dithering_row.set_activatable_widget(dithering)
        self._add_group(_("Output"), [width_row, fps_row, dithering_row])
        return width_row, fps_row, dithering

    def _add_crop_group(self) -> tuple[Adw.ExpanderRow, list[SpinRow]]:
        expander = Adw.ExpanderRow(
            title=_("Crop"),
            subtitle=_("Cut a region out of the video before resizing"),
            show_enable_switch=True,
            enable_expansion=False,
        )
        rows = [
            SpinRow(_(title), _("Pixels"), value, minimum, CROP_MAX_PIXELS)
            for title, value, minimum in CROP_FIELDS
        ]
        for row in rows:
            expander.add_row(row)
        self._add_group(None, [expander])
        return expander, rows

    def _add_group(self, title: str | None, rows: list[Gtk.Widget]) -> None:
        group = Adw.PreferencesGroup()
        if title:
            group.set_title(title)
        for row in rows:
            group.add(row)
        self.add(group)

    def _connect_change_signals(self) -> None:
        self._start_row.connect("changed", self._on_start_changed)
        self._crop_expander.connect("notify::enable-expansion", self._notify_changed)
        self._dithering.connect("notify::active", self._notify_changed)
        for row in (self._duration_row, self._width_row, self._fps_row, *self._crop_rows):
            row.connect_changed(self._on_changed)

    def _on_start_changed(self, *_args: object) -> None:
        self._start_row.remove_css_class(ERROR_CLASS)
        self._on_changed()

    def _notify_changed(self, *_args: object) -> None:
        self._on_changed()
