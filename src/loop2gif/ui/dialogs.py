# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Error, confirmation and About dialogs."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from gi.repository import Adw, Gtk

from loop2gif.app_info import (
    APP_ID,
    APP_NAME,
    DEVELOPER_EMAIL,
    DEVELOPER_NAME,
    ISSUES_URL,
    TAGLINE,
    WEBSITE,
)
from loop2gif.core.translation import translate as _

CLEAR_RESPONSE = "clear"


def show_error(parent: Gtk.Window, heading: str, body: str) -> None:
    dialog = Adw.MessageDialog(transient_for=parent, heading=heading, body=body)
    dialog.add_response("close", _("Close"))
    dialog.present()


def confirm_clear_history(parent: Gtk.Window, on_confirmed: Callable[[], None]) -> None:
    dialog = Adw.MessageDialog(
        transient_for=parent,
        heading=_("Clear history?"),
        body=_("Only the list is removed. Your GIF files are kept."),
    )
    dialog.add_response("cancel", _("Cancel"))
    dialog.add_response(CLEAR_RESPONSE, _("Clear"))
    dialog.set_response_appearance(CLEAR_RESPONSE, Adw.ResponseAppearance.DESTRUCTIVE)
    dialog.set_default_response("cancel")
    dialog.set_close_response("cancel")
    dialog.connect("response", lambda _dialog, response: _confirm(response, on_confirmed))
    dialog.present()


def show_about(parent: Gtk.Window | None, version: str) -> None:
    options = _about_options(version)
    if hasattr(Adw, "AboutDialog"):  # libadwaita 1.5 and newer
        Adw.AboutDialog(**options).present(parent)
    else:
        Adw.AboutWindow(transient_for=parent, **options).present()


def _confirm(response: str, on_confirmed: Callable[[], None]) -> None:
    if response == CLEAR_RESPONSE:
        on_confirmed()


def _about_options(version: str) -> dict[str, Any]:
    return {
        "application_name": APP_NAME,
        "application_icon": APP_ID,
        "developer_name": DEVELOPER_NAME,
        "developers": [f"{DEVELOPER_NAME} <{DEVELOPER_EMAIL}>"],
        "version": version,
        "website": WEBSITE,
        "issue_url": ISSUES_URL,
        "license_type": Gtk.License.MIT_X11,
        "copyright": f"© 2026 {DEVELOPER_NAME}",
        "comments": _(TAGLINE),
    }
