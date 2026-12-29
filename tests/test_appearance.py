# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core import appearance


class ColorSchemeTests(unittest.TestCase):
    def test_choices(self):
        self.assertEqual(appearance.COLOR_SCHEMES, ("system", "light", "dark"))

    def test_values_are_unique(self):
        self.assertEqual(len(set(appearance.COLOR_SCHEMES)), len(appearance.COLOR_SCHEMES))


if __name__ == "__main__":
    unittest.main()
