# TestJobFetcher: Unit tests for the Adzuna job fetcher

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

import requests

from job_processing.job_fetcher import JobFetcher


def make_response(results=None, json_payload=None):
    """Build a fake requests.Response whose .json() returns the given payload."""
    response = MagicMock()
    response.json.return_value = json_payload if json_payload is not None else {"results": results or []}
    return response


class TestJobFetcher(unittest.TestCase):
    def setUp(self):
        self.fetcher = JobFetcher(app_id="my-id", app_key="SECRET-KEY", country="us")

    # - - - - - - - - - url & parameter construction - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_builds_url_and_params_correctly(self, mock_get, _sleep):
        mock_get.return_value = make_response([{"title": "A"}])

        self.fetcher.fetch_job_positions(what="Data Analyst", where="Austin, TX", results_per_page=20, max_pages=1)

        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://api.adzuna.com/v1/api/jobs/us/search/1")
        self.assertEqual(kwargs["params"]["what"], "Data Analyst")
        self.assertEqual(kwargs["params"]["where"], "Austin, TX")
        self.assertEqual(kwargs["params"]["results_per_page"], 20)
        self.assertEqual(kwargs["params"]["app_id"], "my-id")
        self.assertEqual(kwargs["params"]["app_key"], "SECRET-KEY")

    # - - - - - - - - - configuration - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_country_is_used_in_url(self, mock_get, _sleep):
        mock_get.return_value = make_response([{"title": "A"}])
        JobFetcher("id", "key", country="gb").fetch_job_positions(what="x", max_pages=1)
        self.assertIn("/jobs/gb/search/1", mock_get.call_args.args[0])

    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_default_location_is_chicago(self, mock_get, _sleep):
        mock_get.return_value = make_response([{"id": 1}])

        self.fetcher.fetch_job_positions(what="x", max_pages=1)

        self.assertEqual(mock_get.call_args.kwargs["params"]["where"], "Chicago, IL")

    # - - - - - - - - - pagination - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_combines_results_from_all_pages(self, mock_get, _sleep):
        mock_get.side_effect = [
            make_response([{"id": 1}, {"id": 2}]),
            make_response([{"id": 3}]),
            make_response([{"id": 4}]),
        ]

        jobs = self.fetcher.fetch_job_positions(what="x", max_pages=3)

        self.assertEqual([j["id"] for j in jobs], [1, 2, 3, 4])
        self.assertEqual(mock_get.call_count, 3)

    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_requests_pages_in_order(self, mock_get, _sleep):
        mock_get.return_value = make_response([{"id": 1}])

        self.fetcher.fetch_job_positions(what="x", max_pages=3)

        urls = [call.args[0] for call in mock_get.call_args_list]
        self.assertTrue(urls[0].endswith("/search/1"))
        self.assertTrue(urls[1].endswith("/search/2"))
        self.assertTrue(urls[2].endswith("/search/3"))

    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_stops_when_a_page_is_empty(self, mock_get, _sleep):
        mock_get.side_effect = [make_response([{"id": 1}]), make_response([])]

        jobs = self.fetcher.fetch_job_positions(what="x", max_pages=5)

        self.assertEqual(len(jobs), 1)
        self.assertEqual(mock_get.call_count, 2)

    # - - - - - - - - - response handling - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_missing_results_key_is_treated_as_no_jobs(self, mock_get, _sleep):
        mock_get.return_value = make_response(json_payload={"count": 0})

        jobs = self.fetcher.fetch_job_positions(what="x", max_pages=3)

        self.assertEqual(jobs, [])
        self.assertEqual(mock_get.call_count, 1)

    # - - - - - - - - - input validation - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_max_pages_zero_makes_no_requests(self, mock_get, _sleep):
        jobs = self.fetcher.fetch_job_positions(what="x", max_pages=0)

        self.assertEqual(jobs, [])
        mock_get.assert_not_called()

    # - - - - - - - - - error handling - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_returns_partial_results_when_a_later_page_fails(self, mock_get, _sleep):
        mock_get.side_effect = [
            make_response([{"id": 1}]),
            requests.exceptions.ConnectionError("boom"),
        ]

        jobs = self.fetcher.fetch_job_positions(what="x", max_pages=3)

        self.assertEqual(jobs, [{"id": 1}])
        self.assertEqual(mock_get.call_count, 2)

    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_http_error_is_reported_with_status_code(self, mock_get, _sleep):
        bad_response = MagicMock(status_code=401)
        bad_response.raise_for_status.side_effect = requests.exceptions.HTTPError(response=bad_response)
        mock_get.return_value = bad_response

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            jobs = self.fetcher.fetch_job_positions(what="x", max_pages=2)

        self.assertEqual(jobs, [])
        self.assertIn("HTTP 401", buffer.getvalue())
        self.assertEqual(mock_get.call_count, 1)

    # - - - - - - - - - credential protection - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_error_output_never_contains_api_key(self, mock_get, _sleep):
        # Real requests exceptions often embed the full URL (with the key) in their message
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "failed: https://api.adzuna.com/...?app_key=SECRET-KEY"
        )

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.fetcher.fetch_job_positions(what="x", max_pages=1)

        self.assertNotIn("SECRET-KEY", buffer.getvalue())
        self.assertIn("ConnectionError", buffer.getvalue())

    # - - - - - - - - - rate limiting - - - - - - - - - #
    @patch("job_processing.job_fetcher.time.sleep")
    @patch("job_processing.job_fetcher.requests.get")
    def test_sleeps_between_requests_using_delay(self, mock_get, mock_sleep):
        mock_get.return_value = make_response([{"id": 1}])

        self.fetcher.fetch_job_positions(what="x", max_pages=3, delay=2)

        self.assertEqual(mock_sleep.call_count, 3)
        mock_sleep.assert_called_with(2)


if __name__ == "__main__":
    unittest.main()