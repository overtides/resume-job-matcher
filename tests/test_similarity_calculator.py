# TestSimilarityCalculator: Unit tests for the cosine similarity calculator

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from embedding.similarity_calculator import SimilarityCalculator

# Will automatically run test methods
class TestSimilarityCalculator(unittest.TestCase):

    # Tests the basic cosine similarity
    def test_cosine_similarity(self):
        # Vector that represents a vector in an embedding state
        resume_embedding = [1, 0, 0]

        # List of vectors that represents job descriptions
        job_embeddings = [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1]
        ]

        # Expected cosine similarity values
        expected = [
            # Identical similarities
            (0, 1.0),

            # Unrelated similarities
            (1, 0.0), 
            (2, 0.0)
        ]

        # Tests 
        result = SimilarityCalculator.cosine_similarity(resume_embedding, job_embeddings)

        # Loops through results vs. expected results to determine the cosine similarity is accurate
        for r, e in zip(result, expected):
            self.assertEqual(r[0], e[0])
            self.assertAlmostEqual(r[1], e[1], places=5)

    # Tests cosine similarities that use an empty embedding
    def test_empty_embedding_cosine_similarity(self):
        resume_embedding = [1, 0, 0]
        job_embeddings = [
            None,
            [1, 0, 0]
        ]
        
        # Tests the test cases
        result = SimilarityCalculator.cosine_similarity(resume_embedding, job_embeddings)

        # If there is an empty embedding, the cosine similarity is expected to be invalid (-1)
        self.assertEqual(result[0][1], -1)
        # If there is not an empty embedding, the cosine similarity is expected to be normally calculated
        self.assertAlmostEqual(result[1][1], 1.0)

if __name__ == "__main__":
    unittest.main()
