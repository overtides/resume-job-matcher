# MockEmbeddingService: Hashes vectors

import hashlib
import re
from typing import List

from .iembedding_service import IEmbeddingService

class MockEmbeddingService(IEmbeddingService):
    def __init__(self, dims: int = 256):
        self.dims = dims

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        results = []

        for t in texts:
            embedding = self._embed(t)
            results.append(embedding)

        return results

    def _embed(self, text: str) -> List[float]:
        vector = [0.0] * self.dims

        for word in re.findall(r"[a-z0-9+#]+", (text or "").lower()):
            bucket = int(hashlib.md5(word.encode()).hexdigest(), 16) % self.dims
            vector[bucket] += 1.0

        return vector