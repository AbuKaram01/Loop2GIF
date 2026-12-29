# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core import appearance
from loop2gif.core.languages import SYSTEM_DEFAULT
from loop2gif.core.preferences import Preferences


class PreferencesTests(unittest.TestCase):
    def test_defaults(self):
        preferences = Preferences()
        self.assertEqual(preferences.language, SYSTEM_DEFAULT)
        self.assertEqual(preferences.color_scheme, appearance.SYSTEM)
        self.assertTrue(preferences.keep_history)
        self.assertFalse(preferences.welcome_seen)

    def test_round_trip(self):
        original = Preferences(
            language="ar", color_scheme=appearance.DARK, keep_history=False, welcome_seen=True
        )
        self.assertEqual(Preferences.from_dict(original.to_dict()), original)

    def test_missing_values_use_defaults(self):
        self.assertEqual(Preferences.from_dict({}), Preferences())

    def test_mistyped_values_are_ignored(self):
        data = {"language": 5, "keep_history": "yes", "welcome_seen": True}
        self.assertEqual(Preferences.from_dict(data), Preferences(welcome_seen=True))

    def test_every_color_scheme_is_accepted(self):
        for scheme in appearance.COLOR_SCHEMES:
            with self.subTest(scheme=scheme):
                self.assertEqual(
                    Preferences.from_dict({"color_scheme": scheme}).color_scheme, scheme
                )

    def test_an_unknown_color_scheme_falls_back_to_the_system(self):
        for value in ("purple", "", "Dark", 3):
            with self.subTest(value=value):
                self.assertEqual(
                    Preferences.from_dict({"color_scheme": value}).color_scheme, appearance.SYSTEM
                )

    def test_unknown_keys_are_ignored(self):
        self.assertEqual(Preferences.from_dict({"theme": "dark"}), Preferences())


if __name__ == "__main__":
    unittest.main()
