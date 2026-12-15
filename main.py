import argparse
import sys
import os

from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from embedding.coordinator import JobMatcher
from embedding.mock_embedding_service import MockEmbeddingService
from job_processing.job_fetcher import JobFetcher
from job_processing.job_storage import JobStorage
from resume_processing.resume_processor import ResumeProcessor

load_dotenv()

def display_name(value):
    return value.get("display_name") if isinstance(value, dict) else value

def main(use_mock=True, resume_path="Resume.txt", top_n=10, what="Software Engineer", where="Chicago, IL"):
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        raise ValueError("Missing Adzuna API credentials (see .env.example).")
    
    resume_data = ResumeProcessor().process_resume(resume_path)
    if not resume_data:
        print("Failed to parse resume.")
        return None

    resume_text = resume_data.get("text", "")

    if use_mock:
        embedding_service = MockEmbeddingService()
        print("Using MOCK embedding service.")
    else:
        project_id = os.getenv("GOOGLE_PROJECT_ID")
        if not project_id:
            raise ValueError("Missing GOOGLE_PROJECT_ID (see .env.example).")
        from embedding.embedding_service import EmbeddingService
        embedding_service = EmbeddingService(project_id=project_id, location="us-central1")
        print("Using REAL embedding service (API calls will happen).")

    fetcher = JobFetcher(app_id=app_id, app_key=app_key, country="us")
    jobs = fetcher.fetch_job_positions(what=what, where=where, max_pages=3)
    if not jobs:
        print("No jobs were fetched, so there is nothing to match. Try again later or change --what / --where.")
        return []
    JobStorage().save(jobs, "adzuna_jobs.json")

    # JobMatcher embeds the resume and jobs itself, so we only embed once
    top_jobs = JobMatcher(embedding_service).find_top_jobs(resume_text, jobs, top_n=top_n)

    for i, job in enumerate(top_jobs, start=1):
        print(f"{i}. {job['title']} at {display_name(job['company'])} "
        f"({display_name(job['location'])}) - Similarity: {job['similarity']:.4f}")

    return top_jobs

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Match a resume to Adzuna job postings.")
    parser.add_argument("--real", action="store_true", help="use Vertex AI embeddings instead of the offline mock")
    parser.add_argument("--resume", default="Resume.txt", help="path to a .txt resume")
    parser.add_argument("--top", type=int, default=10, help="number of matches to show")
    parser.add_argument("--what", default="Software Engineer", help="job title or keywords to search")
    parser.add_argument("--where", default="Chicago, IL", help="city or region to search")
    args = parser.parse_args()
    main(use_mock=not args.real, resume_path=args.resume, top_n=args.top, what=args.what, where=args.where)