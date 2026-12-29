# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Main window. Wires the form, the action bar and the conversion job together.

Only libadwaita 1.2 and GTK 4.8 APIs are used.
"""

from __future__ import annotations

import contextlib
from pathlib import Path

from gi.repository import Adw, Gdk, Gio, Gtk

from loop2gif.app_info import APP_NAME
from loop2gif.core.history import HistoryEntry
from loop2gif.core.memory import estimate_memory, memory_budget
from loop2gif.core.models import Settings, VideoInfo
from loop2gif.core.preferences import Preferences
from loop2gif.core.translation import isolate_ltr
from loop2gif.core.translation import mark as N_
from loop2gif.core.translation import translate as _
from loop2gif.core.units import format_size
from loop2gif.core.validation import validate
from loop2gif.services.conversion import ConversionError, ConversionJob, JobResult, Outcome
from loop2gif.services.errors import StorageError
from loop2gif.services.history_store import HistoryStore
from loop2gif.services.probe import probe_video
from loop2gif.ui.action_bar import ActionBar
from loop2gif.ui.dialogs import show_error
from loop2gif.ui.file_dialogs import FileDialogs
from loop2gif.ui.settings_form import SettingsForm

WINDOW_WIDTH = 520
WINDOW_HEIGHT = 780
HEAVY_JOB_TEXT = N_("Needs about {size} of memory. Lower the duration, frame rate or width.")
ESTIMATE_TEXT = N_("Estimated memory: {size}")


class Loop2GifWindow(Adw.ApplicationWindow):
    __gtype_name__ = "Loop2GifWindow"

    def __init__(
        self, preferences: Preferences, history_store: HistoryStore, **kwargs: object
    ) -> None:
        super().__init__(
            title=APP_NAME, default_width=WINDOW_WIDTH, default_height=WINDOW_HEIGHT, **kwargs
        )
        self._preferences = preferences
        self._history_store = history_store
        self._video: Path | None = None
        self._video_info: VideoInfo | None = None
        self._pending_settings: Settings | None = None
        self._job: ConversionJob | None = None
        self._dialogs = FileDialogs(self)
        self._form = SettingsForm(on_choose_video=self.choose_video, on_changed=self._refresh)
        self._action_bar = ActionBar(on_create=self.create, on_cancel=self._cancel)
        self._toasts = Adw.ToastOverlay()
        self._compose_layout()
        self._install_open_action()
        self._install_drop_target()
        self.connect("close-request", self._on_close_request)
        self._refresh()

    @property
    def is_busy(self) -> bool:
        return self._job is not None

    # --- Choosing a video ---------------------------------------------------

    def choose_video(self) -> None:
        self._dialogs.open_video(self.load_video)

    def load_video(self, file: Gio.File) -> None:
        path = file.get_path()
        if path is None:
            self._toast(_("Only local files are supported"))
            return
        video = Path(path)
        self._video, self._video_info, self._pending_settings = video, None, None
        self._form.show_video(video, None)
        probe_video(video, lambda info: self._on_probed(video, info))
        self._refresh()

    def reuse(self, settings: Settings) -> None:
        """Load the video of `settings` and fill the form with them."""
        if not settings.video.is_file():
            self._toast(_("The original video was not found"))
            return
        self.load_video(Gio.File.new_for_path(str(settings.video)))
        self._form.apply_settings(settings)
        self._pending_settings = settings

    def current_settings(self) -> Settings | None:
        """What the form holds now, or None while no video is loaded."""
        if self._video is None:
            return None
        return self._form.read_settings_for_estimate(self._video)

    def _on_probed(self, video: Path, info: VideoInfo | None) -> None:
        if info is None or video != self._video:
            return
        self._video_info = info
        self._form.show_video(video, info)
        if self._pending_settings is not None:
            self._form.apply_settings(self._pending_settings)
            self._pending_settings = None
        self._refresh()

    # --- Creating the GIF ---------------------------------------------------

    def create(self) -> None:
        if self._video is None or self._job is not None:
            return
        settings = self._validated_settings(self._video)
        if settings is not None:
            self._dialogs.save_gif(
                settings.default_output_name,
                lambda destination: self.start_conversion(settings, destination),
            )

    def start_conversion(self, settings: Settings, destination: Gio.File) -> None:
        if destination.equal(Gio.File.new_for_path(str(settings.video))):
            self._toast(_("The output cannot replace the input video"))
            return
        job = ConversionJob(
            settings,
            settings.clip_seconds(self._video_info),
            on_progress=self._action_bar.show_progress,
            on_finished=lambda result: self._on_job_finished(result, settings, destination),
        )
        try:
            job.start()
        except ConversionError as error:
            show_error(self, _("Could not start FFmpeg"), str(error))
            return
        self._job = job
        self._set_busy(True)

    def _validated_settings(self, video: Path) -> Settings | None:
        try:
            settings = self._form.read_settings(video)
            validate(settings, self._video_info)
        except ValueError as error:
            self._toast(str(error))
            return None
        return settings

    def _cancel(self) -> None:
        if self._job is not None:
            self._job.cancel()

    def _on_job_finished(
        self, result: JobResult, settings: Settings, destination: Gio.File
    ) -> None:
        job, self._job = self._job, None
        self._set_busy(False)
        if result.outcome is Outcome.SUCCEEDED:
            self._save(job, settings, destination)
        elif result.outcome is Outcome.CANCELLED:
            self._toast(_("Canceled"))
        else:
            show_error(self, _("Could not create the GIF"), result.error_text)

    def _save(self, job: ConversionJob, settings: Settings, destination: Gio.File) -> None:
        try:
            size = job.save_to(destination)
        except StorageError as error:
            show_error(self, _("Could not save the GIF"), str(error))
            return
        self._record_history(settings, destination, size)
        toast = self._toast(_("GIF saved · {size}").format(size=isolate_ltr(format_size(size))))
        toast.set_button_label(_("Open"))
        toast.connect("button-clicked", lambda *_args: self._open(destination))

    def _record_history(self, settings: Settings, destination: Gio.File, size: int) -> None:
        if not self._preferences.keep_history:
            return
        entry = HistoryEntry.create(
            settings, destination.get_basename() or "", destination.get_uri(), size
        )
        # History is a convenience and must never disturb the conversion.
        with contextlib.suppress(StorageError):
            self._history_store.record(entry)

    def _open(self, file: Gio.File) -> None:
        Gtk.show_uri(self, file.get_uri(), Gdk.CURRENT_TIME)

    # --- State --------------------------------------------------------------

    def _refresh(self) -> None:
        if self._video is None:
            self._action_bar.show_no_estimate()
            return
        settings = self._form.read_settings_for_estimate(self._video)
        needed = estimate_memory(settings, self._video_info)
        budget = memory_budget()
        size = isolate_ltr(format_size(needed))
        if budget is not None and needed > budget:
            self._action_bar.show_estimate_warning(_(HEAVY_JOB_TEXT).format(size=size))
        else:
            self._action_bar.show_estimate(_(ESTIMATE_TEXT).format(size=size))

    def _set_busy(self, busy: bool) -> None:
        self._form.set_sensitive(not busy)
        if busy:
            self._action_bar.show_busy()
        else:
            self._action_bar.show_idle()

    # --- Window plumbing ----------------------------------------------------

    def _compose_layout(self) -> None:
        header = Adw.HeaderBar()
        header.pack_end(_menu_button())
        self._form.set_vexpand(True)
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        for widget in (header, self._form, self._action_bar):
            content.append(widget)
        self._toasts.set_child(content)
        self.set_content(self._toasts)

    def _install_open_action(self) -> None:
        action = Gio.SimpleAction.new("open", None)
        action.connect("activate", lambda *_args: self.choose_video())
        self.add_action(action)

    def _install_drop_target(self) -> None:
        target = Gtk.DropTarget.new(Gio.File, Gdk.DragAction.COPY)
        target.connect("drop", self._on_drop)
        self.add_controller(target)

    def _on_drop(self, _target: Gtk.DropTarget, file: Gio.File, _x: float, _y: float) -> bool:
        if self._job is not None:
            return False
        self.load_video(file)
        return True

    def _on_close_request(self, _window: Gtk.Window) -> bool:
        if self._job is not None:
            self._job.abandon()
            self._job = None
        self._action_bar.show_idle()
        return False

    def _toast(self, message: str) -> Adw.Toast:
        toast = Adw.Toast.new(message)
        self._toasts.add_toast(toast)
        return toast


def _menu_button() -> Gtk.MenuButton:
    menu = Gio.Menu()
    menu.append_section(
        None, _menu_section((_("History"), "app.history"), (_("Preferences"), "app.preferences"))
    )
    menu.append_section(
        None, _menu_section((_("Welcome Guide"), "app.welcome"), (_("About Loop2GIF"), "app.about"))
    )
    menu.append_section(None, _menu_section((_("Quit"), "app.quit")))
    return Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu, primary=True)


def _menu_section(*items: tuple[str, str]) -> Gio.Menu:
    section = Gio.Menu()
    for label, action in items:
        section.append(label, action)
    return section
