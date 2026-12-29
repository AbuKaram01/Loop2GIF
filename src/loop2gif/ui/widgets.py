# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Reusable libadwaita rows."""

from __future__ import annotations

from collections.abc import Callable

from gi.repository import Adw, Gtk

from loop2gif.core.limits import Limit

PAGE_STEP_MULTIPLIER = 10


class SpinRow(Adw.ActionRow):
    """A row with a number field on the right."""

    __gtype_name__ = "Loop2GifSpinRow"

    def __init__(
        self, title: str, subtitle: str, value: int, minimum: int, maximum: int, step: int = 1
    ) -> None:
        super().__init__(title=title, subtitle=subtitle)
        adjustment = Gtk.Adjustment(
            value=value,
            lower=minimum,
            upper=maximum,
            step_increment=step,
            page_increment=step * PAGE_STEP_MULTIPLIER,
        )
        self._spin = Gtk.SpinButton(adjustment=adjustment, numeric=True, valign=Gtk.Align.CENTER)
        self.add_suffix(self._spin)
        self.set_activatable_widget(self._spin)

    @property
    def number(self) -> int:
        return self._spin.get_value_as_int()

    @number.setter
    def number(self, value: int) -> None:
        self._spin.set_value(value)

    def set_maximum(self, maximum: int) -> None:
        self._spin.get_adjustment().set_upper(maximum)

    def connect_changed(self, callback: Callable[[], None]) -> None:
        self._spin.connect("value-changed", lambda *_args: callback())


class ChoiceRow(Adw.ActionRow):
    """A row with a few linked buttons of which exactly one is selected."""

    __gtype_name__ = "Loop2GifChoiceRow"

    def __init__(
        self,
        title: str,
        subtitle: str,
        choices: list[tuple[str, str]],
        selected: str,
        on_selected: Callable[[str], None],
    ) -> None:
        super().__init__(title=title, subtitle=subtitle)
        buttons = [(value, Gtk.ToggleButton(label=label)) for value, label in choices]
        leader = buttons[0][1]
        box = Gtk.Box(valign=Gtk.Align.CENTER, css_classes=["linked"])
        for _value, button in buttons:
            if button is not leader:
                button.set_group(leader)
            box.append(button)
        for value, button in buttons:
            button.set_active(value == selected)
        for value, button in buttons:
            button.connect("toggled", self._on_toggled, value, on_selected)
        self.add_suffix(box)

    @staticmethod
    def _on_toggled(
        button: Gtk.ToggleButton, value: str, on_selected: Callable[[str], None]
    ) -> None:
        if button.get_active():
            on_selected(value)


def limit_row(title: str, subtitle: str, limit: Limit, step: int = 1) -> SpinRow:
    return SpinRow(title, subtitle, limit.default, limit.minimum, limit.maximum, step)
