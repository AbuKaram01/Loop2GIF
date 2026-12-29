# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""History: the GIFs created before, with actions on each."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path

from gi.repository import Adw, Gdk, Gio, GLib, Gtk

from loop2gif.core.history import DayGroup, HistoryEntry, group_by_day
from loop2gif.core.models import Settings
from loop2gif.core.timecode import format_duration
from loop2gif.core.translation import align_to_language, isolate_ltr
from loop2gif.core.translation import translate as _
from loop2gif.core.units import format_size
from loop2gif.services.history_store import HistoryStore
from loop2gif.ui.dialogs import confirm_clear_history

WINDOW_WIDTH = 520
WINDOW_HEIGHT = 640
EMPTY_PAGE = "empty"
LIST_PAGE = "list"


class HistoryWindow(Adw.Window):
    __gtype_name__ = "Loop2GifHistoryWindow"

    def __init__(
        self, parent: Gtk.Window, store: HistoryStore, on_reuse: Callable[[Settings], None]
    ) -> None:
        super().__init__(
            title=_("History"),
            transient_for=parent,
            modal=True,
            default_width=WINDOW_WIDTH,
            default_height=WINDOW_HEIGHT,
        )
        self._store = store
        self._on_reuse = on_reuse
        self._groups: list[Adw.PreferencesGroup] = []
        self._list_page = Adw.PreferencesPage()
        self._stack = Gtk.Stack(vexpand=True)
        self._stack.add_named(_empty_page(), EMPTY_PAGE)
        self._stack.add_named(self._list_page, LIST_PAGE)
        self._clear_button = self._build_clear_button()
        self.set_content(self._build_layout())
        self._rebuild()

    def _build_layout(self) -> Gtk.Box:
        header = Adw.HeaderBar()
        header.pack_end(self._clear_button)
        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        layout.append(header)
        layout.append(self._stack)
        return layout

    def _build_clear_button(self) -> Gtk.Button:
        button = Gtk.Button(icon_name="edit-delete-symbolic", tooltip_text=_("Clear history"))
        button.connect("clicked", lambda *_args: confirm_clear_history(self, self._clear))
        return button

    def _clear(self) -> None:
        self._store.clear()
        self._rebuild()

    def _remove(self, entry: HistoryEntry) -> None:
        self._store.remove(entry.id)
        self._rebuild()

    def _reuse(self, entry: HistoryEntry) -> None:
        self.close()
        self._on_reuse(entry.settings)

    def _rebuild(self) -> None:
        for group in self._groups:
            self._list_page.remove(group)
        self._groups = [self._build_group(day) for day in group_by_day(self._store.history.entries)]
        for group in self._groups:
            self._list_page.add(group)
        has_entries = len(self._store.history) > 0
        self._clear_button.set_sensitive(has_entries)
        self._stack.set_visible_child_name(LIST_PAGE if has_entries else EMPTY_PAGE)

    def _build_group(self, day: DayGroup) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=GLib.markup_escape_text(_describe_day(day)))
        for entry in day.entries:
            group.add(self._build_row(entry))
        return group

    def _build_row(self, entry: HistoryEntry) -> Adw.ActionRow:
        output = Gio.File.new_for_uri(entry.output_uri)
        exists = output.query_exists(None)
        row = Adw.ActionRow(
            title=GLib.markup_escape_text(entry.output_name),
            subtitle=GLib.markup_escape_text(_describe_entry(entry, exists)),
            activatable=exists,
        )
        row.add_suffix(
            self._icon_button(
                "view-refresh-symbolic",
                _("Convert again with these settings"),
                lambda: self._reuse(entry),
            )
        )
        row.add_suffix(
            self._icon_button(
                "user-trash-symbolic", _("Remove from history"), lambda: self._remove(entry)
            )
        )
        row.connect(
            "activated", lambda *_args: Gtk.show_uri(self, entry.output_uri, Gdk.CURRENT_TIME)
        )
        return row

    @staticmethod
    def _icon_button(icon: str, tooltip: str, on_click: Callable[[], None]) -> Gtk.Button:
        button = Gtk.Button(
            icon_name=icon, tooltip_text=tooltip, valign=Gtk.Align.CENTER, css_classes=["flat"]
        )
        button.connect("clicked", lambda *_args: on_click())
        return button


def _empty_page() -> Adw.StatusPage:
    return Adw.StatusPage(
        icon_name="document-open-recent-symbolic",
        title=_("No conversions yet"),
        description=_("The GIFs you create appear here."),
    )


def _describe_day(group: DayGroup) -> str:
    age = group.days_ago(date.today())
    if age == 0:
        return _("Today")
    if age == 1:
        return _("Yesterday")
    return group.day.isoformat()


def _describe_entry(entry: HistoryEntry, exists: bool) -> str:
    settings = entry.settings
    details = _("{time} · {width} px · {fps} fps · {length} · {size}").format(
        time=entry.created_at.astimezone().strftime("%H:%M"),
        width=settings.width,
        fps=settings.fps,
        length=format_duration(settings.duration_seconds),
        size=format_size(entry.output_bytes),
    )
    lines = [Path(settings.video).name, isolate_ltr(details)]
    if not exists:
        lines.append(_("The GIF was moved or deleted"))
    return "\n".join(align_to_language(line) for line in lines)
