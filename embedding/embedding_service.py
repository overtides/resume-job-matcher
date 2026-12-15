# EmbeddingService: Vertex AI implementation of IEmbeddingService

from typing import List
from .iembedding_service import IEmbeddingService

MODEL_NAME = "gemini-embedding-001"
BATCH_SIZE = 20

class EmbeddingService(IEmbeddingService):
    def __init__(self, project_id:str, location:str):
        from google import genai
        self._client = genai.Client(vertexai=True, project=project_id, location=location)

    # Generates a list of embeddings based on job entry data
    def generate_embeddings(self, texts:List[str]) -> List[List[float]]:
        results: List[List[float]] = []

        for text in texts:
            empty_list: List[float] = []
            results.append(empty_list)

        indexed = []

        for i, t in enumerate(texts):
            if t and t.strip():
                indexed.append((i, t))

        for start in range(0, len(indexed), BATCH_SIZE):
            batch = indexed[start:start + BATCH_SIZE]
            batch_texts = []

            for i, t in batch:
                batch_texts.append(t)
                
            response = self._client.models.embed_content(model=MODEL_NAME,contents=batch_texts,)

            for item, emb in zip(batch, response.embeddings):
                i, text = item
                results[i] = list(emb.values)

        return results
