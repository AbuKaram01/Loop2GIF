# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from loop2gif.core.history import History, HistoryEntry, group_by_day
from loop2gif.core.models import Crop, Settings

UTC = timezone.utc
NOON = datetime(2026, 12, 29, 12, 0, tzinfo=UTC)


def make_entry(name="clip.gif", created_at=NOON, **settings):
    settings = Settings(Path("/videos/clip.mp4"), **settings)
    return HistoryEntry.create(settings, name, f"file:///out/{name}", 1234, created_at)


class HistoryEntryTests(unittest.TestCase):
    def test_round_trip_keeps_every_field(self):
        crop = Crop(640, 360, 10, 20)
        entry = make_entry(start_seconds=12.5, duration_seconds=7, width=320, fps=24, crop=crop)
        restored = HistoryEntry.from_dict(entry.to_dict())
        self.assertEqual(restored, entry)

    def test_round_trip_without_crop(self):
        entry = make_entry(bayer_dithering=False)
        self.assertEqual(HistoryEntry.from_dict(entry.to_dict()), entry)

    def test_ids_are_unique(self):
        self.assertNotEqual(make_entry().id, make_entry().id)

    def test_naive_timestamps_are_read_as_utc(self):
        data = make_entry().to_dict()
        data["created_at"] = "2026-12-29T12:00:00"
        self.assertEqual(HistoryEntry.from_dict(data).created_at, NOON)

    def test_malformed_data_raises(self):
        for data in ({}, {"id": "x"}, {**make_entry().to_dict(), "created_at": "yesterday"}):
            with self.subTest(data=data), self.assertRaises((KeyError, TypeError, ValueError)):
                HistoryEntry.from_dict(data)


class HistoryTests(unittest.TestCase):
    def test_newest_entry_comes_first(self):
        history = History()
        first, second = make_entry("a.gif"), make_entry("b.gif")
        history.add(first)
        history.add(second)
        self.assertEqual(history.entries, (second, first))

    def test_the_limit_drops_the_oldest(self):
        history = History(limit=2)
        entries = [make_entry(f"{n}.gif") for n in range(3)]
        for entry in entries:
            history.add(entry)
        self.assertEqual(history.entries, (entries[2], entries[1]))

    def test_remove(self):
        history = History()
        entry = make_entry()
        history.add(entry)
        self.assertTrue(history.remove(entry.id))
        self.assertFalse(history.remove(entry.id))
        self.assertEqual(len(history), 0)

    def test_clear(self):
        history = History([make_entry(), make_entry()])
        history.clear()
        self.assertEqual(len(history), 0)

    def test_round_trip(self):
        history = History([make_entry("a.gif"), make_entry("b.gif", fps=30)])
        self.assertEqual(History.from_dict(history.to_dict()).entries, history.entries)

    def test_malformed_entries_are_skipped(self):
        good = make_entry().to_dict()
        history = History.from_dict({"entries": [good, {"id": "broken"}, 5, None]})
        self.assertEqual(len(history), 1)

    def test_unusable_data_gives_an_empty_history(self):
        for data in ({}, {"entries": "no"}, {"entries": None}):
            with self.subTest(data=data):
                self.assertEqual(len(History.from_dict(data)), 0)

    def test_loading_respects_the_limit(self):
        stored = History([make_entry(f"{n}.gif") for n in range(5)]).to_dict()
        self.assertEqual(len(History.from_dict(stored, limit=3)), 3)


class GroupByDayTests(unittest.TestCase):
    def test_groups_by_day_in_order(self):
        today = [make_entry("a.gif", NOON), make_entry("b.gif", NOON - timedelta(hours=1))]
        older = [make_entry("c.gif", NOON - timedelta(days=2))]
        groups = group_by_day(today + older, UTC)
        self.assertEqual([len(group.entries) for group in groups], [2, 1])
        self.assertEqual(groups[0].day, NOON.date())

    def test_days_ago(self):
        groups = group_by_day([make_entry(created_at=NOON - timedelta(days=1))], UTC)
        self.assertEqual(groups[0].days_ago(NOON.date()), 1)

    def test_no_entries_no_groups(self):
        self.assertEqual(group_by_day([], UTC), [])


if __name__ == "__main__":
    unittest.main()
