# TestJobStorage: Unit tests for saving and merging job data

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout

from job_processing.job_storage import JobStorage


class TestJobStorage(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "jobs.json")
        self.storage = JobStorage()

    def tearDown(self):
        self.temp_dir.cleanup()

    def read_file(self):
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def write_raw(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    # - - - - - - - - - save & serialization - - - - - - - - - #
    def test_save_writes_json_that_can_be_read_back(self):
        data = [{"id": "1", "title": "Engineer"}, {"id": "2", "title": "Analyst"}]
        self.storage.save(data, self.path)
        self.assertEqual(self.read_file(), data)

    def test_save_empty_list(self):
        self.storage.save([], self.path)
        self.assertEqual(self.read_file(), [])

    def test_save_overwrites_existing_file(self):
        self.storage.save([{"id": "old"}], self.path)
        self.storage.save([{"id": "new"}], self.path)
        self.assertEqual(self.read_file(), [{"id": "new"}])

    def test_save_preserves_unicode(self):
        data = [{"title": "Développeur — São Paulo"}]
        self.storage.save(data, self.path)
        self.assertEqual(self.read_file(), data)

    # - - - - - - - - - save error handling - - - - - - - - - #
    def test_save_to_invalid_path_prints_error_and_does_not_raise(self):
        bad_path = os.path.join(self.temp_dir.name, "missing_folder", "jobs.json")
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.storage.save([{"id": 1}], bad_path)
        self.assertIn("Error saving data", buffer.getvalue())

    def test_save_unserializable_data_prints_error_and_does_not_raise(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.storage.save([{"bad": {1, 2, 3}}], self.path)  # sets are not JSON serializable
        self.assertIn("Error saving data", buffer.getvalue())

    # - - - - - - - - - merge & duplicate prevention - - - - - - - - - #
    def test_merge_appends_only_items_not_already_stored(self):
        self.storage.save([{"id": "1"}, {"id": "2"}], self.path)

        merged = self.storage.merge([{"id": "2"}, {"id": "3"}], self.path)

        self.assertEqual(merged, [{"id": "1"}, {"id": "2"}, {"id": "3"}])

    def test_merge_with_all_duplicates_adds_nothing(self):
        existing = [{"id": "1"}, {"id": "2"}]
        self.storage.save(existing, self.path)
        self.assertEqual(self.storage.merge(list(existing), self.path), existing)

    # - - - - - - - - - merge ordering & data integrity - - - - - - - - - #
    def test_merge_does_not_modify_the_file_on_disk(self):
        self.storage.save([{"id": "1"}], self.path)
        self.storage.merge([{"id": "2"}], self.path)
        self.assertEqual(self.read_file(), [{"id": "1"}])

    def test_merge_keeps_existing_items_first(self):
        self.storage.save([{"id": "old"}], self.path)
        merged = self.storage.merge([{"id": "new"}], self.path)
        self.assertEqual(merged[0], {"id": "old"})

    # - - - - - - - - - merge edge cases & error handling - - - - - - - - - #
    def test_merge_returns_new_data_when_file_does_not_exist(self):
        new = [{"id": "1"}]
        self.assertEqual(self.storage.merge(new, self.path), new)

    def test_merge_with_empty_new_data_returns_existing(self):
        existing = [{"id": "1"}]
        self.storage.save(existing, self.path)
        self.assertEqual(self.storage.merge([], self.path), existing)

    def test_merge_with_corrupt_file_falls_back_to_new_data(self):
        self.write_raw("{ this is not valid json")
        new = [{"id": "1"}]

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            merged = self.storage.merge(new, self.path)

        self.assertEqual(merged, new)
        self.assertIn("Error reading existing file", buffer.getvalue())

    def test_merge_with_empty_file_falls_back_to_new_data(self):
        self.write_raw("")
        new = [{"id": "1"}]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.storage.merge(new, self.path), new)

    def test_items_with_different_fields_are_not_considered_duplicates(self):
        # Documents current behaviour: equality is whole-dict, so a changed field = a new item
        self.storage.save([{"id": "1", "salary": 100}], self.path)
        merged = self.storage.merge([{"id": "1", "salary": 120}], self.path)
        self.assertEqual(len(merged), 2)

    # - - - - - - - - - save & merge integration - - - - - - - - - #
    def test_save_and_merge_creates_file_when_missing(self):
        self.storage.save_and_merge([{"id": "1"}], self.path)
        self.assertEqual(self.read_file(), [{"id": "1"}])

    def test_save_and_merge_accumulates_across_calls(self):
        self.storage.save_and_merge([{"id": "1"}], self.path)
        self.storage.save_and_merge([{"id": "2"}], self.path)
        self.assertEqual(self.read_file(), [{"id": "1"}, {"id": "2"}])

    def test_save_and_merge_is_idempotent(self):
        batch = [{"id": "1"}, {"id": "2"}]
        self.storage.save_and_merge(batch, self.path)
        self.storage.save_and_merge(batch, self.path)
        self.assertEqual(self.read_file(), batch)

if __name__ == "__main__":
    unittest.main()