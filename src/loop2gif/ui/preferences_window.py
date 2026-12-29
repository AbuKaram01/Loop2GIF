# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Preferences: language and history."""

from __future__ import annotations

from collections.abc import Callable

from gi.repository import Adw, Gtk

from loop2gif.core.appearance import DARK, LIGHT, SYSTEM
from loop2gif.core.languages import LANGUAGES, SYSTEM_DEFAULT
from loop2gif.core.preferences import Preferences
from loop2gif.core.translation import translate as _
from loop2gif.services.history_store import HistoryStore
from loop2gif.ui.appearance import apply_color_scheme
from loop2gif.ui.dialogs import confirm_clear_history
from loop2gif.ui.widgets import ChoiceRow


class PreferencesWindow(Adw.PreferencesWindow):
    __gtype_name__ = "Loop2GifPreferencesWindow"

    def __init__(
        self,
        parent: Gtk.Window,
        preferences: Preferences,
        history_store: HistoryStore,
        language_locked: bool,
        on_language_selected: Callable[[str], None],
        on_changed: Callable[[], None],
    ) -> None:
        super().__init__(title=_("Preferences"), transient_for=parent, modal=True)
        self.set_search_enabled(False)
        self._preferences = preferences
        self._history_store = history_store
        self._codes = [SYSTEM_DEFAULT, *(language.code for language in LANGUAGES)]
        page = Adw.PreferencesPage()
        page.add(self._build_appearance_group(language_locked, on_language_selected, on_changed))
        page.add(self._build_history_group(on_changed))
        self.add(page)

    def _build_appearance_group(
        self,
        language_locked: bool,
        on_language_selected: Callable[[str], None],
        on_changed: Callable[[], None],
    ) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=_("Appearance"))
        group.add(self._build_theme_row(on_changed))
        group.add(self._build_language_row(language_locked, on_language_selected))
        return group

    def _build_theme_row(self, on_changed: Callable[[], None]) -> ChoiceRow:
        return ChoiceRow(
            title=_("Theme"),
            subtitle=_("Applies immediately"),
            choices=[(SYSTEM, _("Follow system")), (LIGHT, _("Light")), (DARK, _("Dark"))],
            selected=self._preferences.color_scheme,
            on_selected=lambda value: self._on_color_scheme(value, on_changed),
        )

    def _on_color_scheme(self, value: str, on_changed: Callable[[], None]) -> None:
        self._preferences.color_scheme = value
        apply_color_scheme(value)
        on_changed()

    def _build_language_row(self, locked: bool, on_selected: Callable[[str], None]) -> Adw.ComboRow:
        names = [_("System default"), *(language.native_name for language in LANGUAGES)]
        row = Adw.ComboRow(
            title=_("Language"),
            subtitle=_("Not available during a conversion") if locked else _("Applies immediately"),
            model=Gtk.StringList.new(names),
            sensitive=not locked,
        )
        row.set_selected(self._codes.index(self._preferences.language))
        row.connect(
            "notify::selected", lambda widget, _p: on_selected(self._codes[widget.get_selected()])
        )
        return row

    def _build_history_group(self, on_changed: Callable[[], None]) -> Adw.PreferencesGroup:
        switch = Gtk.Switch(active=self._preferences.keep_history, valign=Gtk.Align.CENTER)
        switch.connect(
            "notify::active", lambda widget, _p: self._on_keep_history(widget, on_changed)
        )
        keep_row = Adw.ActionRow(
            title=_("Save history"), subtitle=_("Keep a list of the GIFs you create")
        )
        keep_row.add_suffix(switch)
        keep_row.set_activatable_widget(switch)

        clear = Gtk.Button(
            label=_("Clear…"), valign=Gtk.Align.CENTER, css_classes=["destructive-action"]
        )
        clear.connect(
            "clicked", lambda *_args: confirm_clear_history(self, self._history_store.clear)
        )
        clear_row = Adw.ActionRow(
            title=_("Clear history"), subtitle=_("Remove every entry from the list")
        )
        clear_row.add_suffix(clear)

        group = Adw.PreferencesGroup(title=_("History"))
        group.add(keep_row)
        group.add(clear_row)
        return group

    def _on_keep_history(self, switch: Gtk.Switch, on_changed: Callable[[], None]) -> None:
        self._preferences.keep_history = switch.get_active()
        on_changed()
