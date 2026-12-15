# TestMain: Checks that the command-line search options reach the job fetcher
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main

FAKE_JOBS = [
    {"title": "Backend Engineer", "company": {"display_name": "A"},
     "location": {"display_name": "Austin, TX"}, "description": "python docker linux"},
    {"title": "Nurse", "company": {"display_name": "B"},
     "location": {"display_name": "Austin, TX"}, "description": "patient care hospital"},
]

class TestMain(unittest.TestCase):
    def setUp(self):
        # A small resume file, so the test does not depend on the real Resume.txt
        self.temp_dir = tempfile.TemporaryDirectory()
        self.resume_path = os.path.join(self.temp_dir.name, "resume.txt")
        with open(self.resume_path, "w", encoding="utf-8") as f:
            f.write("EDUCATION\nBS Computer Science\nTECHNICAL SKILLS\nPython, Docker, Linux")

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_main(self, **options):
        fake_fetcher = MagicMock()
        fake_fetcher.fetch_job_positions.return_value = FAKE_JOBS

        env = {"ADZUNA_APP_ID": "test-id", "ADZUNA_APP_KEY": "test-key"}
        with patch.dict(os.environ, env), \
             patch("main.JobFetcher", return_value=fake_fetcher), \
             patch("main.JobStorage"):
            top_jobs = main.main(use_mock=True, resume_path=self.resume_path, **options)

        fetch_args = fake_fetcher.fetch_job_positions.call_args.kwargs
        return top_jobs, fetch_args

    def test_default_search_is_software_engineer_in_chicago(self):
        _, fetch_args = self.run_main()
        self.assertEqual(fetch_args["what"], "Software Engineer")
        self.assertEqual(fetch_args["where"], "Chicago, IL")

    def test_custom_job_and_location_are_passed_to_fetcher(self):
        _, fetch_args = self.run_main(what="Data Analyst", where="Austin, TX")
        self.assertEqual(fetch_args["what"], "Data Analyst")
        self.assertEqual(fetch_args["where"], "Austin, TX")

    def test_results_are_ranked_for_a_custom_search(self):
        top_jobs, _ = self.run_main(what="Backend Engineer", where="Austin, TX", top_n=2)
        self.assertEqual(top_jobs[0]["title"], "Backend Engineer")

if __name__ == "__main__":
    unittest.main()