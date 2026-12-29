# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest
from pathlib import Path

from loop2gif.core.command import (
    build_ffmpeg_command,
    build_ffprobe_command,
    build_filter_graph,
)
from loop2gif.core.models import Crop, Settings

VIDEO = Path("/videos/clip.mp4")
OUTPUT = Path("/tmp/out.gif")
DEFAULT_GRAPH = (
    "fps=15,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];"
    "[s1][p]paletteuse=dither=bayer:bayer_scale=5"
)


class FilterGraphTests(unittest.TestCase):
    def test_default_graph(self):
        self.assertEqual(build_filter_graph(Settings(VIDEO)), DEFAULT_GRAPH)

    def test_crop_comes_first(self):
        settings = Settings(VIDEO, crop=Crop(640, 360, 10, 20))
        self.assertEqual(build_filter_graph(settings), "crop=640:360:10:20," + DEFAULT_GRAPH)

    def test_dithering_can_be_turned_off(self):
        graph = build_filter_graph(Settings(VIDEO, bayer_dithering=False))
        self.assertTrue(graph.endswith("[s1][p]paletteuse"))

    def test_palette_is_built_and_used_in_the_same_graph(self):
        graph = build_filter_graph(Settings(VIDEO))
        self.assertEqual(graph.count("palettegen"), 1)
        self.assertEqual(graph.count("paletteuse"), 1)


class FfmpegCommandTests(unittest.TestCase):
    def test_seeks_before_the_input(self):
        command = build_ffmpeg_command(Settings(VIDEO, start_seconds=2, duration_seconds=5), OUTPUT)
        self.assertLess(command.index("-ss"), command.index("-i"))
        self.assertEqual(command[command.index("-ss") + 1], "2.000")
        self.assertEqual(command[command.index("-t") + 1], "5.000")

    def test_does_not_seek_at_zero(self):
        self.assertNotIn("-ss", build_ffmpeg_command(Settings(VIDEO), OUTPUT))

    def test_skips_audio_subtitles_and_data(self):
        command = build_ffmpeg_command(Settings(VIDEO), OUTPUT)
        self.assertTrue({"-an", "-sn", "-dn"} <= set(command))

    def test_ends_with_the_output(self):
        command = build_ffmpeg_command(Settings(VIDEO), OUTPUT)
        self.assertEqual(command[-4:], ["-f", "gif", "-y", str(OUTPUT)])

    def test_prefix_and_binary(self):
        command = build_ffmpeg_command(Settings(VIDEO), OUTPUT, "/bin/ffmpeg", ["nice", "-n", "10"])
        self.assertEqual(command[:4], ["nice", "-n", "10", "/bin/ffmpeg"])

    def test_input_path_is_absolute(self):
        command = build_ffmpeg_command(Settings(Path("relative.mp4")), OUTPUT)
        self.assertTrue(Path(command[command.index("-i") + 1]).is_absolute())


class FfprobeCommandTests(unittest.TestCase):
    def test_reads_the_first_video_stream_as_json(self):
        command = build_ffprobe_command(VIDEO)
        self.assertEqual(command[0], "ffprobe")
        self.assertIn("v:0", command)
        self.assertEqual(command[-3:], ["-of", "json", str(VIDEO)])


if __name__ == "__main__":
    unittest.main()
