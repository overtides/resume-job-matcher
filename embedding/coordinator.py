# Coordinator: Organizes embedding interface

from .iembedding_service import IEmbeddingService
from .similarity_calculator import SimilarityCalculator
from .top_job_selector import TopJobSelector

class JobMatcher:
    def __init__(self, embedding_service: IEmbeddingService):
        self.embedding_service = embedding_service
        self.similarity_calculator = SimilarityCalculator()
        self.top_job_selector = TopJobSelector()

    def find_top_jobs(self, resume_text, jobs_data, top_n=10):
        # Extracts job descriptions
        job_descriptions = []

        for job in jobs_data:
            description = job.get("description", "")
            job_descriptions.append(description)
            
        # Abstractly generates embeddings
        resume_embedding = self.embedding_service.generate_embeddings([resume_text])[0]
        job_embeddings = self.embedding_service.generate_embeddings(job_descriptions)

        # Computes similarities
        similarities = self.similarity_calculator.cosine_similarity(resume_embedding, job_embeddings)

        # Select the top N jobs based on similarity
        top_jobs_list = self.top_job_selector.select_top_jobs(jobs_data, similarities, top_n=top_n)
        return top_jobs_list