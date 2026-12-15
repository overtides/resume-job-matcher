# TopJobSelector: Picks the N highest-scoring jobs

class TopJobSelector:
    @staticmethod
    def select_top_jobs(jobs:list, similarities:list, top_n:int=10) -> list:
        ranked = sorted(similarities, key=lambda pair: pair[1], reverse=True)

        top_jobs = []

        for index, similarity in ranked[:top_n]:
            if index < len(jobs):
                job = jobs[index]
                top_jobs.append({
                    "title": job.get("title"),
                    "company": job.get("company"),
                    "location": job.get("location"),
                    "similarity": similarity,
                })

        return top_jobs