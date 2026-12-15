# TestSimilarityCalculator: Unit tests for the cosine similarity calculator

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from embedding.similarity_calculator import SimilarityCalculator

class TestSimilarityCalculator(unittest.TestCase):
    # - - - - - - - - - cosine similarity calculation - - - - - - - - - #
    def test_cosine_similarity(self):
        resume_embedding = [1, 0, 0]

        job_embeddings = [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1]
        ]

        expected = [
            (0, 1.0),
            (1, 0.0), 
            (2, 0.0)
        ]

        result = SimilarityCalculator.cosine_similarity(resume_embedding, job_embeddings)

        for r, e in zip(result, expected):
            self.assertEqual(r[0], e[0])
            self.assertAlmostEqual(r[1], e[1], places=5)

    # - - - - - - - - - empty & invalid embedding handling - - - - - - - - - #
    def test_empty_embedding_cosine_similarity(self):
        resume_embedding = [1, 0, 0]
        job_embeddings = [
            None,
            [1, 0, 0]
        ]
        
        result = SimilarityCalculator.cosine_similarity(resume_embedding, job_embeddings)

        self.assertEqual(result[0][1], -1)
        self.assertAlmostEqual(result[1][1], 1.0)

if __name__ == "__main__":
    unittest.main()
