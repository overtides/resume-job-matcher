# TestTopJobSelector: Unit tests for top job selector

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from embedding.top_job_selector import TopJobSelector

class TestTopJobSelector(unittest.TestCase):
    # - - - - - - - - - top job selection & ranking - - - - - - - - - #
    def test_select_top_jobs(self):
        jobs = [
            {"title": "A", "company": "X", "location": "NY"},
            {"title": "B", "company": "Y", "location": "SF"},
            {"title": "C", "company": "Z", "location": "LA"}
        ]

        similarities = [(0, 0.5), (1, 0.9), (2, 0.1)]
        top_jobs = TopJobSelector.select_top_jobs(jobs, similarities, top_n=2)

        self.assertEqual(len(top_jobs), 2)
        self.assertEqual(top_jobs[0]["title"], "B")
        self.assertEqual(top_jobs[1]["title"], "A")

    # - - - - - - - - - selection boundary cases - - - - - - - - - #
    def test_case_with_fewer_jobs_than_N_number(self):
        jobs = [
                {"title": "A",
                "company": "Y",
                "location": "IL"}
                ]
        similarities = [(0, 0.7)]
        top_jobs = TopJobSelector.select_top_jobs(jobs, similarities, top_n=7)

        self.assertEqual(len(top_jobs), 1)

if __name__ == "__main__":
    unittest.main()