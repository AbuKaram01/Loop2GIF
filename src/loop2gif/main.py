# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Application entry point."""

from __future__ import annotations

import contextlib
import sys
from collections.abc import Callable
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, Gtk

from loop2gif.app_info import APP_ID
from loop2gif.core.languages import SYSTEM_DEFAULT, Language
from loop2gif.core.models import Settings
from loop2gif.services import language as language_service
from loop2gif.services.errors import StorageError
from loop2gif.services.history_store import HistoryStore
from loop2gif.services.paths import history_path, preferences_path
from loop2gif.services.preferences_store import PreferencesStore
from loop2gif.ui.appearance import apply_color_scheme
from loop2gif.ui.dialogs import show_about
from loop2gif.ui.history_window import HistoryWindow
from loop2gif.ui.language import apply_text_direction
from loop2gif.ui.preferences_window import PreferencesWindow
from loop2gif.ui.welcome_window import WelcomeWindow
from loop2gif.ui.window import Loop2GifWindow


class Application(Adw.Application):
    def __init__(self, version: str, localedir: Path | None = None) -> None:
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.HANDLES_OPEN)
        self._version = version
        self._localedir = localedir
        self._preferences_store = PreferencesStore(preferences_path())
        self._history_store = HistoryStore(history_path())
        self._main_window: Loop2GifWindow | None = None
        self._dialog: Gtk.Window | None = None
        self._install_actions()

    def do_startup(self) -> None:
        Adw.Application.do_startup(self)
        Gtk.Window.set_default_icon_name(APP_ID)
        apply_color_scheme(self._preferences_store.preferences.color_scheme)
        self._activate_language()

    def do_activate(self) -> None:
        self._present_main_window()

    def do_open(self, files: list[Gio.File], _count: int, _hint: str) -> None:
        window = self._present_main_window()
        window.load_video(files[0])

    # --- Windows ------------------------------------------------------------

    def _present_main_window(self) -> Loop2GifWindow:
        window = self._main_window or self._create_main_window()
        window.present()
        self._show_welcome_on_first_run()
        return window

    def _create_main_window(self) -> Loop2GifWindow:
        self._main_window = Loop2GifWindow(
            preferences=self._preferences_store.preferences,
            history_store=self._history_store,
            application=self,
        )
        return self._main_window

    def _open_dialog(self, dialog: Gtk.Window) -> None:
        self._dialog = dialog
        dialog.connect("close-request", self._on_dialog_closed)
        dialog.present()

    def _on_dialog_closed(self, _dialog: Gtk.Window) -> bool:
        self._dialog = None
        return False

    def _close_dialog(self) -> None:
        if self._dialog is not None:
            self._dialog.destroy()
            self._dialog = None

    def _show_welcome_on_first_run(self) -> None:
        preferences = self._preferences_store.preferences
        if not preferences.welcome_seen:
            preferences.welcome_seen = True
            self._save_preferences()
            self._on_welcome()

    # --- Actions ------------------------------------------------------------

    def _install_actions(self) -> None:
        actions = {
            "about": self._on_about,
            "welcome": self._on_welcome,
            "preferences": self._on_preferences,
            "history": self._on_history,
            "quit": lambda *_args: self.quit(),
        }
        for name, callback in actions.items():
            self._add_action(name, callback)
        self.set_accels_for_action("app.quit", ["<primary>q"])
        self.set_accels_for_action("app.preferences", ["<primary>comma"])
        self.set_accels_for_action("app.history", ["<primary>h"])
        self.set_accels_for_action("win.open", ["<primary>o"])

    def _add_action(self, name: str, callback: Callable[..., None]) -> None:
        action = Gio.SimpleAction.new(name, None)
        action.connect("activate", callback)
        self.add_action(action)

    def _on_about(self, *_args: object) -> None:
        show_about(self._main_window, self._version)

    def _on_welcome(self, *_args: object) -> None:
        if self._main_window is not None:
            self._open_dialog(WelcomeWindow(self._main_window))

    def _on_history(self, *_args: object) -> None:
        if self._main_window is not None:
            self._open_dialog(
                HistoryWindow(self._main_window, self._history_store, self._reuse_settings)
            )

    def _on_preferences(self, *_args: object) -> None:
        if self._main_window is None:
            return
        self._open_dialog(
            PreferencesWindow(
                self._main_window,
                self._preferences_store.preferences,
                self._history_store,
                language_locked=self._main_window.is_busy,
                on_language_selected=self._apply_language,
                on_changed=self._save_preferences,
            )
        )

    def _reuse_settings(self, settings: Settings) -> None:
        if self._main_window is not None:
            self._main_window.reuse(settings)

    # --- Language -----------------------------------------------------------

    def _activate_language(self) -> Language:
        preference = self._preferences_store.preferences.language
        language = language_service.choose_language(preference)
        if preference == SYSTEM_DEFAULT:
            language_service.restore_system_environment()
        else:
            language_service.export_to_environment(language)
        language_service.activate(language, self._localedir)
        apply_text_direction(language)
        return language

    def _apply_language(self, code: str) -> None:
        """Switch language now by rebuilding the windows in the new language."""
        self._preferences_store.preferences.language = code
        self._save_preferences()
        self._activate_language()
        self._rebuild_windows()

    def _rebuild_windows(self) -> None:
        old = self._main_window
        settings = old.current_settings() if old is not None else None
        self._close_dialog()
        new = self._create_main_window()
        if old is not None:
            old.destroy()
        new.present()
        if settings is not None:
            new.reuse(settings)
        self._on_preferences()

    def _save_preferences(self) -> None:
        # Preferences are a convenience and must never stop the app.
        with contextlib.suppress(StorageError):
            self._preferences_store.save()


def main(version: str, localedir: str | None = None) -> int:
    path = Path(localedir) if localedir else None
    return Application(version, path).run(sys.argv)
