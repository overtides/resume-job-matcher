# TestJobMatcher: Unit tests for the top job matcher

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from embedding.coordinator import JobMatcher
from embedding.mock_embedding_service import MockEmbeddingService

class TestJobMatcher(unittest.TestCase):
    def setUp(self):
        self.mock_embed_service = MockEmbeddingService()
        self.matcher = JobMatcher(self.mock_embed_service)
        self.jobs_data = [
            {"title": "Engineer", "company": "AHC", "location": "IL", "description": "C++ developer"},
            {"title": "Analyst", "company": "XQZ", "location": "MO", "description": "Data analysis"}
        ]

    # - - - - - - - - - basic functionality  - - - - - - - - - #
    def test_basic_find_top_jobs(self):
        resume_text = "C++ developer"
        top_jobs = self.matcher.find_top_jobs(resume_text, self.jobs_data, top_n=1)

        self.assertEqual(len(top_jobs), 1)
        self.assertIn("title", top_jobs[0])
        self.assertIn("similarity", top_jobs[0])

    # - - - - - - - - - similarity ranking - - - - - - - - - #
    def test_best_match_ranks_first(self):
        jobs = [
            {"title": "Chef", "company": "A", "location": "IL", "description": "cook kitchen food menu"},
            {"title": "Backend", "company": "B", "location": "IL", "description": "python docker linux sql backend developer"},
            {"title": "Nurse", "company": "C", "location": "IL", "description": "patient care hospital"},
        ]

        top = self.matcher.find_top_jobs("Python developer with Docker and Linux", jobs, top_n=3)
        self.assertEqual(top[0]["title"], "Backend")
        self.assertGreater(top[0]["similarity"], top[1]["similarity"])

    # - - - - - - - - - input & edge case handling - - - - - - - - - #
    def test_jobs_in_empty_list(self):
        resume_text = "Game developer"
        top_jobs = self.matcher.find_top_jobs(resume_text, [], top_n=5)
        self.assertEqual(top_jobs, [])

    def test_empty_resume_text(self):
        resume_text = ""
        top_jobs = self.matcher.find_top_jobs(resume_text, self.jobs_data, top_n=2)

        self.assertEqual(len(top_jobs), 2)
        for job in top_jobs:
            self.assertIn("similarity", job)

    # - - - - - - - - - missing data handling - - - - - - - - - #
    def test_jobs_with_missing_descriptions(self):
        jobs_data = [
            {"title": "Engineer", "company": "AHC", "location": "IL"}, 
            {"title": "Analyst", "company": "XQZ", "location": "MO", "description": "Data analysis"}
        ]

        resume_text = "Developer"
        top_jobs = self.matcher.find_top_jobs(resume_text, jobs_data, top_n=2)

        self.assertEqual(len(top_jobs), 2)
        self.assertIn("similarity", top_jobs[0])


if __name__ == "__main__":
    unittest.main()