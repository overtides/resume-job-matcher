# TestMain: Checks that the command-line search options reach the job fetcher
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

import main
from embedding.top_job_selector import TopJobSelector

FAKE_JOBS = [
    {"title": "Backend Engineer", "company": {"display_name": "A"},
     "location": {"display_name": "Austin, TX"}, "description": "python docker linux"},
    {"title": "Nurse", "company": {"display_name": "B"},
     "location": {"display_name": "Austin, TX"}, "description": "patient care hospital"},
]

MIXED_JOBS = FAKE_JOBS + [
    {"title": "Chef", "company": "Plain String Co",
     "location": "Austin, TX", "description": "cook kitchen food"},
]

ENV = {"ADZUNA_APP_ID": "test-id", "ADZUNA_APP_KEY": "test-key"}

class TestMain(unittest.TestCase):
    def setUp(self):
        # A small resume file, so the test does not depend on the real Resume.txt
        self.temp_dir = tempfile.TemporaryDirectory()
        self.resume_path = os.path.join(self.temp_dir.name, "resume.txt")
        with open(self.resume_path, "w", encoding="utf-8") as f:
            f.write("EDUCATION\nBS Computer Science\nTECHNICAL SKILLS\nPython, Docker, Linux")

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_main(self, jobs=FAKE_JOBS, env=ENV, **options):
        options.setdefault("use_mock", True)
        options.setdefault("resume_path", self.resume_path)

        self.fake_fetcher = MagicMock()
        self.fake_fetcher.fetch_job_positions.return_value = jobs
        self.fake_storage = MagicMock()

        buffer = io.StringIO()

        with patch.dict(os.environ, env, clear=True), \
             patch("main.JobFetcher", return_value=self.fake_fetcher), \
             patch("main.JobStorage", return_value=self.fake_storage), \
             redirect_stdout(buffer):
            top_jobs = main.main(**options)

        self.output = buffer.getvalue()

        call = self.fake_fetcher.fetch_job_positions.call_args
        fetch_args = call.kwargs if call else None
        return top_jobs, fetch_args

    # - - - - - - - - - search options - - - - - - - - - #
    def test_default_search_is_software_engineer_in_chicago(self):
        _, fetch_args = self.run_main()
        self.assertEqual(fetch_args["what"], "Software Engineer")
        self.assertEqual(fetch_args["where"], "Chicago, IL")

    def test_custom_job_and_location_are_passed_to_fetcher(self):
        _, fetch_args = self.run_main(what="Data Analyst", where="Austin, TX")
        self.assertEqual(fetch_args["what"], "Data Analyst")
        self.assertEqual(fetch_args["where"], "Austin, TX")

    def test_fetcher_receives_max_pages_of_three(self):
        _, fetch_args = self.run_main()
        self.assertEqual(fetch_args["max_pages"], 3)

    def test_results_are_ranked_for_a_custom_search(self):
        top_jobs, _ = self.run_main(what="Backend Engineer", where="Austin, TX", top_n=2)
        self.assertEqual(top_jobs[0]["title"], "Backend Engineer")

    # - - - - - - - - - credentials - - - - - - - - - #
    def test_missing_credentials_raise_value_error(self):
        with self.assertRaises(ValueError):
            self.run_main(env={})

    def test_missing_only_app_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.run_main(env={"ADZUNA_APP_ID": "test-id"})

    def test_real_service_requires_google_project_id(self):
        with self.assertRaises(ValueError):
            self.run_main(use_mock=False)

    # - - - - - - - - - failure paths - - - - - - - - - #
    def test_unparseable_resume_returns_none_and_skips_fetching(self):
        with patch("main.ResumeProcessor") as mock_processor:
            mock_processor.return_value.process_resume.return_value = None
            top_jobs, _ = self.run_main()
        self.assertIsNone(top_jobs)
        self.assertIn("Failed to parse resume", self.output)
        self.fake_fetcher.fetch_job_positions.assert_not_called()

    def test_no_jobs_fetched_returns_empty_list_and_skips_saving(self):
        top_jobs, _ = self.run_main(jobs=[])
        self.assertEqual(top_jobs, [])
        self.fake_storage.save.assert_not_called()
        self.assertIn("No jobs were fetched", self.output)

    # - - - - - - - - - saving - - - - - - - - - #
    def test_fetched_jobs_are_saved_to_adzuna_jobs_json(self):
        self.run_main()
        self.fake_storage.save.assert_called_once_with(FAKE_JOBS, "adzuna_jobs.json")

    # - - - - - - - - - ranking and output  - - - - - - - - - #
    def test_top_n_limits_number_of_results(self):
        top_jobs, _ = self.run_main(jobs=MIXED_JOBS, top_n=2)
        self.assertEqual(len(top_jobs), 2)

    def test_top_n_larger_than_job_count_returns_all_jobs(self):
        top_jobs, _ = self.run_main(jobs=MIXED_JOBS, top_n=50)
        self.assertEqual(len(top_jobs), len(MIXED_JOBS))

    def test_results_are_sorted_by_similarity_descending(self):
        top_jobs, _ = self.run_main(jobs=MIXED_JOBS, top_n=3)
        scores = [job["similarity"] for job in top_jobs]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_output_handles_company_as_dict_or_string(self):
        self.run_main(jobs=MIXED_JOBS, top_n=3)
        self.assertIn("Backend Engineer at A", self.output)
        self.assertIn("Plain String Co", self.output)

    def test_mock_embedding_service_message_is_printed(self):
        self.run_main()
        self.assertIn("Using MOCK embedding service", self.output)

    # - - - - - - - - - display_name helper - - - - - - - - - #
    def test_display_name_returns_value_for_dict(self):
        self.assertEqual(main.display_name({"display_name": "Acme"}), "Acme")

    def test_display_name_returns_string_unchanged(self):
        self.assertEqual(main.display_name("Acme"), "Acme")

    def test_display_name_returns_none_for_dict_without_display_name(self):
        self.assertIsNone(main.display_name({"other": "x"}))

if __name__ == "__main__":
    unittest.main()