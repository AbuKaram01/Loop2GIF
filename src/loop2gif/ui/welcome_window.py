# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Welcome guide. Opens on first run and from the main menu."""

from __future__ import annotations

from dataclasses import dataclass

from gi.repository import Adw, Gdk, Gtk

from loop2gif.app_info import APP_ID
from loop2gif.core.translation import mark as N_
from loop2gif.core.translation import translate as _

WINDOW_WIDTH = 460
WINDOW_HEIGHT = 540
SPACING = 12
MARGIN = 18


@dataclass(frozen=True)
class GuidePage:
    icon: str
    title: str
    description: str


PAGES = (
    GuidePage(
        APP_ID,
        N_("Welcome to Loop2GIF"),
        N_("Turn any video, or just a part of it, into a GIF in seconds."),
    ),
    GuidePage(
        "folder-videos-symbolic",
        N_("Choose a video"),
        N_(
            "Drop a video on the window or press Choose."
            " Its size and length are read automatically."
        ),
    ),
    GuidePage(
        "edit-cut-symbolic",
        N_("Set up the clip"),
        N_("Pick the start time, duration, width and frame rate. You can also crop a region."),
    ),
    GuidePage(
        "power-profile-performance-symbolic",
        N_("Fast and light"),
        N_(
            "Everything is encoded in one pass at low priority, so your computer stays"
            " responsive. A memory estimate warns you before a heavy job."
        ),
    ),
    GuidePage(
        "document-open-recent-symbolic",
        N_("History and languages"),
        N_(
            "Find your past GIFs in History and convert them again with the same settings."
            " Change the language in Preferences."
        ),
    ),
)


class WelcomeWindow(Adw.Window):
    __gtype_name__ = "Loop2GifWelcomeWindow"

    def __init__(self, parent: Gtk.Window) -> None:
        super().__init__(
            title=_("Welcome"),
            transient_for=parent,
            modal=True,
            default_width=WINDOW_WIDTH,
            default_height=WINDOW_HEIGHT,
        )
        self._carousel = Adw.Carousel(vexpand=True, interactive=True)
        self._pages = [_build_page(page) for page in PAGES]
        for page in self._pages:
            self._carousel.append(page)
        self._back = Gtk.Button(label=_("Back"), css_classes=["pill"])
        self._next = Gtk.Button(css_classes=["pill", "suggested-action"])
        self._back.connect("clicked", lambda *_args: self._go(-1))
        self._next.connect("clicked", lambda *_args: self._on_next())
        self._carousel.connect("notify::position", lambda *_args: self._update_buttons())
        self.set_content(self._build_layout())
        self._install_escape_to_close()
        self._update_buttons()

    def _build_layout(self) -> Gtk.Box:
        dots = Adw.CarouselIndicatorDots(carousel=self._carousel)
        buttons = Gtk.Box(spacing=SPACING, halign=Gtk.Align.CENTER, margin_bottom=MARGIN)
        buttons.append(self._back)
        buttons.append(self._next)
        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=SPACING)
        layout.append(Adw.HeaderBar(title_widget=Gtk.Label()))
        for widget in (self._carousel, dots, buttons):
            layout.append(widget)
        return layout

    def _current_index(self) -> int:
        return round(self._carousel.get_position())

    def _is_last(self) -> bool:
        return self._current_index() >= len(self._pages) - 1

    def _go(self, step: int) -> None:
        target = min(max(self._current_index() + step, 0), len(self._pages) - 1)
        self._carousel.scroll_to(self._pages[target], True)

    def _on_next(self) -> None:
        if self._is_last():
            self.close()
        else:
            self._go(1)

    def _update_buttons(self) -> None:
        self._back.set_sensitive(self._current_index() > 0)
        self._next.set_label(_("Get Started") if self._is_last() else _("Next"))

    def _install_escape_to_close(self) -> None:
        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self._on_key_pressed)
        self.add_controller(keys)

    def _on_key_pressed(
        self, _controller: Gtk.EventControllerKey, keyval: int, *_rest: object
    ) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False


def _build_page(page: GuidePage) -> Adw.StatusPage:
    return Adw.StatusPage(
        icon_name=page.icon,
        title=_(page.title),
        description=_(page.description),
        hexpand=True,
        vexpand=True,
    )
