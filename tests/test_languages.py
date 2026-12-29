# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core.languages import (
    ENGLISH,
    LANGUAGES,
    SYSTEM_DEFAULT,
    find_language,
    resolve_language,
)


class FindLanguageTests(unittest.TestCase):
    def test_finds_known_codes(self):
        self.assertEqual(find_language("ar").native_name, "العربية")
        self.assertIsNone(find_language("xx"))

    def test_right_to_left_languages(self):
        codes = [language.code for language in LANGUAGES if language.right_to_left]
        self.assertEqual(codes, ["ar", "fa", "he"])

    def test_codes_are_unique(self):
        codes = [language.code for language in LANGUAGES]
        self.assertEqual(len(codes), len(set(codes)))

    def test_system_default_is_not_a_language_code(self):
        self.assertIsNone(find_language(SYSTEM_DEFAULT))


class ResolveLanguageTests(unittest.TestCase):
    def test_a_chosen_language_wins_over_the_system(self):
        self.assertEqual(resolve_language("fr", ["de_DE.UTF-8"]).code, "fr")

    def test_uses_the_first_supported_system_language(self):
        names = ["sw_KE", "ar_EG.UTF-8", "ar_EG", "ar", "C"]
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, names).code, "ar")

    def test_matches_the_full_code_before_the_base(self):
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, ["pt_BR.UTF-8"]).code, "pt_BR")

    def test_maps_bare_base_codes(self):
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, ["pt_PT"]).code, "pt_BR")
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, ["zh_TW"]).code, "zh_CN")

    def test_maps_the_legacy_hebrew_code(self):
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, ["iw_IL.UTF-8"]).code, "he")

    def test_new_languages_resolve_from_regional_system_names(self):
        for name, code in (
            ("fa_IR", "fa"),
            ("hi_IN", "hi"),
            ("id_ID", "id"),
            ("ko_KR.UTF-8", "ko"),
            ("uk_UA", "uk"),
            ("vi_VN", "vi"),
        ):
            with self.subTest(name=name):
                self.assertEqual(resolve_language(SYSTEM_DEFAULT, [name]).code, code)

    def test_ignores_encodings_and_modifiers(self):
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, ["tr_TR.UTF-8@euro"]).code, "tr")

    def test_falls_back_to_english(self):
        self.assertEqual(resolve_language(SYSTEM_DEFAULT, ["C", "sw_KE"]), ENGLISH)
        self.assertEqual(resolve_language("unknown", []), ENGLISH)


if __name__ == "__main__":
    unittest.main()
