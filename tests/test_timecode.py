# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core.timecode import (
    TimecodeError,
    format_duration,
    format_timestamp,
    parse_timestamp,
)


class ParseTimestampTests(unittest.TestCase):
    def test_accepts_seconds_minutes_and_hours(self):
        self.assertEqual(parse_timestamp("90"), 90)
        self.assertEqual(parse_timestamp("1:30"), 90)
        self.assertEqual(parse_timestamp("0:01:30"), 90)

    def test_accepts_decimals_and_surrounding_spaces(self):
        self.assertEqual(parse_timestamp(" 1.5 "), 1.5)

    def test_rejects_malformed_text(self):
        for text in ("", "abc", "1:2:3:4", "1.5:30", "-3", "1:"):
            with self.subTest(text=text), self.assertRaises(TimecodeError):
                parse_timestamp(text)

    def test_rejects_sixty_or_more_after_the_first_part(self):
        with self.assertRaises(TimecodeError):
            parse_timestamp("12:75")

    def test_error_is_a_value_error(self):
        self.assertTrue(issubclass(TimecodeError, ValueError))


class FormatDurationTests(unittest.TestCase):
    def test_minutes_and_hours(self):
        self.assertEqual(format_duration(0), "0:00")
        self.assertEqual(format_duration(75), "1:15")
        self.assertEqual(format_duration(3725), "1:02:05")


class FormatTimestampTests(unittest.TestCase):
    def test_whole_seconds_use_clock_format(self):
        self.assertEqual(format_timestamp(90), "1:30")

    def test_fractions_are_kept(self):
        self.assertEqual(format_timestamp(12.5), "12.5")

    def test_result_can_be_parsed_back(self):
        for seconds in (0, 5, 90, 3725, 12.5):
            with self.subTest(seconds=seconds):
                self.assertEqual(parse_timestamp(format_timestamp(seconds)), seconds)


if __name__ == "__main__":
    unittest.main()
