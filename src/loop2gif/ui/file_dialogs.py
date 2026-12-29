# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""File choosers. They use portals inside a Flatpak sandbox."""

from __future__ import annotations

from collections.abc import Callable

from gi.repository import Gio, Gtk

from loop2gif.core.translation import translate as _

FileCallback = Callable[[Gio.File], None]


class FileDialogs:
    def __init__(self, parent: Gtk.Window) -> None:
        self._parent = parent
        self._active: Gtk.FileChooserNative | None = None

    def open_video(self, on_selected: FileCallback) -> None:
        chooser = self._new_chooser(_("Choose a video"), Gtk.FileChooserAction.OPEN, _("Open"))
        chooser.add_filter(_mime_filter(_("Videos"), "video/*"))
        chooser.add_filter(_pattern_filter(_("All files"), "*"))
        self._present(chooser, on_selected)

    def save_gif(self, suggested_name: str, on_selected: FileCallback) -> None:
        chooser = self._new_chooser(_("Save GIF"), Gtk.FileChooserAction.SAVE, _("Save"))
        chooser.set_current_name(suggested_name)
        chooser.add_filter(_mime_filter(_("GIF images"), "image/gif"))
        self._present(chooser, on_selected)

    def _new_chooser(
        self, title: str, action: Gtk.FileChooserAction, accept_label: str
    ) -> Gtk.FileChooserNative:
        return Gtk.FileChooserNative(
            title=title,
            transient_for=self._parent,
            action=action,
            accept_label=accept_label,
            cancel_label=_("Cancel"),
        )

    def _present(self, chooser: Gtk.FileChooserNative, on_selected: FileCallback) -> None:
        chooser.connect("response", self._on_response, on_selected)
        self._active = chooser  # keeps the dialog alive while it is open
        chooser.show()

    def _on_response(
        self, chooser: Gtk.FileChooserNative, response: int, on_selected: FileCallback
    ) -> None:
        self._active = None
        if response == Gtk.ResponseType.ACCEPT:
            on_selected(chooser.get_file())


def _mime_filter(name: str, mime_type: str) -> Gtk.FileFilter:
    file_filter = Gtk.FileFilter()
    file_filter.set_name(name)
    file_filter.add_mime_type(mime_type)
    return file_filter


def _pattern_filter(name: str, pattern: str) -> Gtk.FileFilter:
    file_filter = Gtk.FileFilter()
    file_filter.set_name(name)
    file_filter.add_pattern(pattern)
    return file_filter
