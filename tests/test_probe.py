# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest

from loop2gif.core.models import VideoInfo
from loop2gif.core.probe import parse_probe_output


class ParseProbeOutputTests(unittest.TestCase):
    def test_reads_size_and_stream_duration(self):
        text = '{"streams":[{"width":1280,"height":720,"duration":"10.5"}],"format":{}}'
        self.assertEqual(parse_probe_output(text), VideoInfo(1280, 720, 10.5))

    def test_falls_back_to_the_container_duration(self):
        text = '{"streams":[{"width":10,"height":20}],"format":{"duration":"3.0"}}'
        self.assertEqual(parse_probe_output(text), VideoInfo(10, 20, 3.0))

    def test_swaps_size_for_sideways_rotation(self):
        text = (
            '{"streams":[{"width":1280,"height":720,'
            '"side_data_list":[{"rotation":-90}]}],"format":{}}'
        )
        info = parse_probe_output(text)
        self.assertEqual((info.width, info.height), (720, 1280))

    def test_keeps_size_for_half_turn_rotation(self):
        text = (
            '{"streams":[{"width":1280,"height":720,'
            '"side_data_list":[{"rotation":180}]}],"format":{}}'
        )
        info = parse_probe_output(text)
        self.assertEqual((info.width, info.height), (1280, 720))

    def test_returns_none_for_unusable_output(self):
        for text in ("", "nope", "{}", '{"streams":[]}', '{"streams":[{"width":"x","height":1}]}'):
            with self.subTest(text=text):
                self.assertIsNone(parse_probe_output(text))


if __name__ == "__main__":
    unittest.main()
