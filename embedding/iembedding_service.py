# IEmbeddingService: Abstract interface for turning text into vectors
from abc import ABC, abstractmethod
from typing import List

class IEmbeddingService(ABC):
    @abstractmethod
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        pass