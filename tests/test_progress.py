# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core.progress import completion_fraction, parse_encoded_seconds


class ParseEncodedSecondsTests(unittest.TestCase):
    def test_reads_the_encoded_time(self):
        self.assertEqual(parse_encoded_seconds("out_time_us=2500000"), 2.5)

    def test_ignores_other_lines_and_unknown_times(self):
        for line in ("frame=10", "progress=end", "out_time_us=N/A", "out_time_us=-5", ""):
            with self.subTest(line=line):
                self.assertIsNone(parse_encoded_seconds(line))


class CompletionFractionTests(unittest.TestCase):
    def test_is_the_ratio(self):
        self.assertEqual(completion_fraction(2.5, 5), 0.5)

    def test_never_exceeds_one(self):
        self.assertEqual(completion_fraction(9, 5), 1.0)

    def test_survives_a_zero_expected_length(self):
        self.assertEqual(completion_fraction(1, 0), 1.0)


if __name__ == "__main__":
    unittest.main()
