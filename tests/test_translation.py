# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import gettext
import unittest
from dataclasses import replace
from pathlib import Path

from loop2gif.core import translation
from loop2gif.core.models import Settings
from loop2gif.core.translation import translate as _
from loop2gif.core.validation import SettingsError, validate


class FakeTranslations(gettext.NullTranslations):
    def __init__(self, catalog):
        super().__init__()
        self._catalog = catalog

    def gettext(self, message):
        return self._catalog.get(message, message)


class TranslationTests(unittest.TestCase):
    def tearDown(self):
        translation.set_translations(gettext.NullTranslations())  # also resets direction

    def test_returns_the_message_without_a_catalog(self):
        self.assertEqual(_("Cancel"), "Cancel")

    def test_uses_the_active_catalog(self):
        translation.set_translations(FakeTranslations({"Cancel": "إلغاء"}))
        self.assertEqual(_("Cancel"), "إلغاء")

    def test_unknown_messages_fall_back_to_english(self):
        translation.set_translations(FakeTranslations({}))
        self.assertEqual(_("Cancel"), "Cancel")

    def test_mark_does_not_change_the_text(self):
        self.assertEqual(translation.mark("Cancel"), "Cancel")

    def test_isolate_ltr_does_nothing_for_left_to_right_languages(self):
        self.assertEqual(translation.isolate_ltr("63 MB"), "63 MB")

    def test_isolate_ltr_wraps_text_for_right_to_left_languages(self):
        translation.set_translations(gettext.NullTranslations(), right_to_left=True)
        wrapped = translation.isolate_ltr("63 MB")
        self.assertEqual(wrapped, "\u206663 MB\u2069")

    def test_align_to_language_marks_lines_only_for_right_to_left_languages(self):
        self.assertEqual(translation.align_to_language("a.mp4"), "a.mp4")
        translation.set_translations(gettext.NullTranslations(), right_to_left=True)
        self.assertEqual(translation.align_to_language("a.mp4"), "\u200fa.mp4")

    def test_the_language_direction_is_reset_with_the_catalog(self):
        translation.set_translations(gettext.NullTranslations(), right_to_left=True)
        translation.set_translations(gettext.NullTranslations())
        self.assertEqual(translation.isolate_ltr("63 MB"), "63 MB")

    def test_error_messages_follow_the_active_language(self):
        template = "Duration must be between {minimum} and {maximum} seconds"
        translation.set_translations(FakeTranslations({template: "المدة بين {minimum} و{maximum}"}))
        settings = replace(Settings(Path(__file__)), duration_seconds=0)
        with self.assertRaises(SettingsError) as raised:
            validate(settings)
        self.assertEqual(str(raised.exception), "المدة بين 1 و600")


if __name__ == "__main__":
    unittest.main()
