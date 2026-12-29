# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
import tempfile
import unittest
from pathlib import Path

from loop2gif.core.preferences import Preferences
from loop2gif.services.errors import StorageError
from loop2gif.services.history_store import HistoryStore
from loop2gif.services.json_store import JsonStore
from loop2gif.services.preferences_store import PreferencesStore
from tests.test_history import make_entry


class StoreTestCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)


class JsonStoreTests(StoreTestCase):
    def test_missing_file_reads_as_empty(self):
        self.assertEqual(JsonStore(self.directory / "none.json").read(), {})

    def test_write_then_read(self):
        store = JsonStore(self.directory / "data.json")
        store.write({"name": "العربية"})
        self.assertEqual(store.read(), {"name": "العربية"})

    def test_creates_missing_folders(self):
        store = JsonStore(self.directory / "a" / "b" / "data.json")
        store.write({"x": 1})
        self.assertEqual(store.read(), {"x": 1})

    def test_damaged_file_reads_as_empty(self):
        path = self.directory / "data.json"
        path.write_text("{not json")
        self.assertEqual(JsonStore(path).read(), {})

    def test_a_non_object_reads_as_empty(self):
        path = self.directory / "data.json"
        path.write_text("[1, 2]")
        self.assertEqual(JsonStore(path).read(), {})

    def test_no_temporary_file_is_left_behind(self):
        JsonStore(self.directory / "data.json").write({"x": 1})
        self.assertEqual([p.name for p in self.directory.iterdir()], ["data.json"])

    def test_write_failure_raises_storage_error(self):
        blocker = self.directory / "blocker"
        blocker.write_text("a file, not a folder")
        with self.assertRaises(StorageError):
            JsonStore(blocker / "data.json").write({"x": 1})


class PreferencesStoreTests(StoreTestCase):
    def test_starts_with_defaults(self):
        self.assertEqual(PreferencesStore(self.directory / "p.json").preferences, Preferences())

    def test_saved_values_come_back(self):
        path = self.directory / "p.json"
        store = PreferencesStore(path)
        store.preferences.language = "fr"
        store.preferences.welcome_seen = True
        store.save()
        self.assertEqual(
            PreferencesStore(path).preferences, Preferences(language="fr", welcome_seen=True)
        )


class HistoryStoreTests(StoreTestCase):
    def test_recorded_entries_persist(self):
        path = self.directory / "h.json"
        entry = make_entry()
        HistoryStore(path).record(entry)
        self.assertEqual(HistoryStore(path).history.entries, (entry,))

    def test_remove_persists(self):
        path = self.directory / "h.json"
        store = HistoryStore(path)
        entry = make_entry()
        store.record(entry)
        store.remove(entry.id)
        self.assertEqual(len(HistoryStore(path).history), 0)

    def test_clear_persists(self):
        path = self.directory / "h.json"
        store = HistoryStore(path)
        store.record(make_entry())
        store.clear()
        self.assertEqual(len(HistoryStore(path).history), 0)


if __name__ == "__main__":
    unittest.main()
