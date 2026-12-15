# JobFetcher: Fetches raw data from API

import requests
import time

class JobFetcher:
    def __init__(self, app_id:str, app_key:str, country:str):
        self.app_id = app_id
        self.app_key = app_key
        self.country = country

    def fetch_job_positions(self, what:str, where="Chicago, IL", results_per_page=50, max_pages=5, delay=1) -> list:
        all_results = []

        # API parameters
        for page in range(1, max_pages + 1):
            base_url = f"https://api.adzuna.com/v1/api/jobs/{self.country}/search/{page}"
            params = {
                "app_id": self.app_id,
                "app_key": self.app_key,
                "what": what,
                "where": where,
                "results_per_page": results_per_page,
                "content-type": "application/json"
            }

            try:
                response = requests.get(base_url, params=params)
                response.raise_for_status()

                data = response.json()
                results = data.get("results", [])
                
                if not results:
                    print(f"No jobs found on page {page}. Stopping...")
                    break

                all_results.extend(results)
                time.sleep(delay)

            except requests.exceptions.RequestException as e:
                # Do not print the exception itself (contains API key in URL)
                status = getattr(e.response, "status_code", None)
                reason = f"HTTP {status}" if status else type(e).__name__
                print(f"Error fetching page #{page}: {reason}")
                break

        return all_results