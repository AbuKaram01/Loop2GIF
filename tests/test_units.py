# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core.units import GIB, KIB, MIB, format_size


class FormatSizeTests(unittest.TestCase):
    def test_each_unit(self):
        self.assertEqual(format_size(512), "512 B")
        self.assertEqual(format_size(2 * KIB), "2.0 KB")
        self.assertEqual(format_size(300 * KIB), "300 KB")
        self.assertEqual(format_size(8.3 * MIB), "8.3 MB")
        self.assertEqual(format_size(5 * GIB), "5.0 GB")


if __name__ == "__main__":
    unittest.main()
