# SimilarityCalculator: Cosine similarity calculation between resume and job embeddings
import numpy as np

class SimilarityCalculator:
    INVALID = -1.0

    @staticmethod
    def cosine_similarity(resume_embedding:list, job_embeddings:list) -> list:
        resume = np.asarray(resume_embedding, dtype=float)
        resume_norm = np.linalg.norm(resume) if resume.size else 0.0

        similarities = []

        for index, job_embedding in enumerate(job_embeddings):
            score = SimilarityCalculator.INVALID

            if job_embedding is not None and len(job_embedding) and resume_norm:
                job = np.asarray(job_embedding, dtype=float)
                job_norm = np.linalg.norm(job)

                if job_norm:
                    score = float(np.dot(resume, job) / (resume_norm * job_norm))
            similarities.append((index, score))

        return similarities