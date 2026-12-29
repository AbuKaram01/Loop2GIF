# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Bottom bar: memory estimate and Create button, or progress and Cancel."""

from __future__ import annotations

from collections.abc import Callable

from gi.repository import GLib, Gtk

from loop2gif.core.translation import mark as N_
from loop2gif.core.translation import translate as _

IDLE_PAGE = "idle"
BUSY_PAGE = "busy"
OUTER_MARGIN = 24
TOP_MARGIN = 6
SPACING = 12
PULSE_INTERVAL_MS = 100
ANALYZING_TEXT = N_("Analyzing colors…")
WARNING_CLASS = "error"


class ActionBar(Gtk.Stack):
    __gtype_name__ = "Loop2GifActionBar"

    def __init__(self, on_create: Callable[[], None], on_cancel: Callable[[], None]) -> None:
        super().__init__(
            margin_start=OUTER_MARGIN,
            margin_end=OUTER_MARGIN,
            margin_top=TOP_MARGIN,
            margin_bottom=OUTER_MARGIN,
        )
        self._estimate = Gtk.Label(
            css_classes=["dim-label", "caption"], wrap=True, justify=Gtk.Justification.CENTER
        )
        self._create_button = _pill_button(_("Create GIF"), on_create, "suggested-action")
        self._status = Gtk.Label(css_classes=["dim-label"])
        self._progress = Gtk.ProgressBar()
        self._pulse_source: int | None = None
        self.add_named(self._build_idle_page(), IDLE_PAGE)
        self.add_named(self._build_busy_page(on_cancel), BUSY_PAGE)

    def show_no_estimate(self) -> None:
        self._set_estimate("", is_warning=False)
        self._create_button.set_sensitive(False)

    def show_estimate(self, text: str) -> None:
        self._set_estimate(text, is_warning=False)
        self._create_button.set_sensitive(True)

    def show_estimate_warning(self, text: str) -> None:
        self._set_estimate(text, is_warning=True)
        self._create_button.set_sensitive(False)

    def show_idle(self) -> None:
        self._stop_pulsing()
        self._progress.set_fraction(0)
        self.set_visible_child_name(IDLE_PAGE)

    def show_busy(self) -> None:
        self._status.set_label(_(ANALYZING_TEXT))
        self._progress.set_fraction(0)
        self._start_pulsing()
        self.set_visible_child_name(BUSY_PAGE)

    def show_progress(self, fraction: float) -> None:
        self._stop_pulsing()
        self._progress.set_fraction(fraction)
        self._status.set_label(_("Encoding… {percent}").format(percent=f"{fraction:.0%}"))

    def _build_idle_page(self) -> Gtk.Box:
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=SPACING)
        page.append(self._estimate)
        page.append(self._create_button)
        return page

    def _build_busy_page(self, on_cancel: Callable[[], None]) -> Gtk.Box:
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=SPACING)
        page.append(self._status)
        page.append(self._progress)
        page.append(_pill_button(_("Cancel"), on_cancel))
        return page

    def _set_estimate(self, text: str, is_warning: bool) -> None:
        self._estimate.set_label(text)
        if is_warning:
            self._estimate.add_css_class(WARNING_CLASS)
        else:
            self._estimate.remove_css_class(WARNING_CLASS)

    def _start_pulsing(self) -> None:
        if self._pulse_source is None:
            self._pulse_source = GLib.timeout_add(PULSE_INTERVAL_MS, self._pulse)

    def _stop_pulsing(self) -> None:
        if self._pulse_source is not None:
            GLib.source_remove(self._pulse_source)
            self._pulse_source = None

    def _pulse(self) -> bool:
        self._progress.pulse()
        return GLib.SOURCE_CONTINUE


def _pill_button(label: str, on_click: Callable[[], None], *extra_classes: str) -> Gtk.Button:
    button = Gtk.Button(label=label, halign=Gtk.Align.CENTER, css_classes=["pill", *extra_classes])
    button.connect("clicked", lambda *_args: on_click())
    return button
