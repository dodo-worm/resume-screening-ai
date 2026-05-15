"""
Embedding Engine Module

Semantic similarity computation using sentence-transformers.
Uses the all-MiniLM-L6-v2 model for efficient and accurate embeddings.
"""

import numpy as np
from typing import List, Tuple, Union, Optional, Dict
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class EmbeddingEngine:
    """Handles text embedding and semantic similarity computation."""

    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the embedding engine.

        Args:
            model_name: Name of the sentence-transformer model to use
        """
        self.model_name = model_name
        self.model = None
        self._is_loaded = False

    def load_model(self):
        """Load the sentence-transformer model."""
        if not self._is_loaded:
            try:
                self.model = SentenceTransformer(self.model_name)
                self._is_loaded = True
            except Exception as e:
                raise RuntimeError(f"Failed to load model '{self.model_name}': {str(e)}")

    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._is_loaded

    def embed_text(self, text: Union[str, List[str]]) -> np.ndarray:
        """
        Generate embeddings for text.

        Args:
            text: Single text string or list of text strings

        Returns:
            Numpy array of embeddings
        """
        if not self._is_loaded:
            self.load_model()

        if isinstance(text, str):
            text = [text]

        embeddings = self.model.encode(text, convert_to_numpy=True)
        return embeddings

    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Compute semantic similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score between 0 and 1
        """
        if not self._is_loaded:
            self.load_model()

        embeddings = self.embed_text([text1, text2])
        similarity = cosine_similarity(
            embeddings[0].reshape(1, -1),
            embeddings[1].reshape(1, -1)
        )[0][0]

        return float(similarity)

    def compute_similarity_batch(self, texts1: List[str], texts2: List[str]) -> List[float]:
        """
        Compute pairwise semantic similarities between two lists of texts.

        Args:
            texts1: First list of texts
            texts2: Second list of texts

        Returns:
            List of similarity scores
        """
        if not self._is_loaded:
            self.load_model()

        if len(texts1) != len(texts2):
            raise ValueError("Both text lists must have the same length")

        embeddings = self.embed_text(texts1 + texts2)
        embeddings1 = embeddings[:len(texts1)]
        embeddings2 = embeddings[len(texts1):]

        similarities = cosine_similarity(embeddings1, embeddings2)
        return similarities.diagonal().tolist()

    def compute_text_similarity_with_summary(self, resume_text: str, job_text: str) -> Dict[str, float]:
        """
        Compute multiple similarity scores between resume and job description.

        Args:
            resume_text: Full resume text
            job_text: Full job description text

        Returns:
            Dictionary with various similarity metrics
        """
        if not self._is_loaded:
            self.load_model()

        # Overall similarity
        overall_similarity = self.compute_similarity(resume_text, job_text)

        # Split into sections and compute similarities
        resume_lines = [line.strip() for line in resume_text.split('\n') if line.strip()]
        job_lines = [line.strip() for line in job_text.split('\n') if line.strip()]

        # Experience section similarity (usually first half of resume)
        exp_end = len(resume_lines) // 2
        resume_exp = ' '.join(resume_lines[:exp_end]) if exp_end > 0 else resume_text
        exp_similarity = self.compute_similarity(resume_exp, job_text)

        # Skills similarity
        skills_similarity = self.compute_similarity(resume_text[:2000], job_text[:2000])

        return {
            'overall_similarity': round(overall_similarity, 4),
            'experience_similarity': round(exp_similarity, 4),
            'skills_similarity': round(skills_similarity, 4),
        }

    def find_most_relevant_sections(self, text: str, reference: str, n: int = 3) -> List[Tuple[str, float]]:
        """
        Find the most relevant sections of text compared to a reference.

        Args:
            text: Text to search within
            reference: Reference text to compare against
            n: Number of top sections to return

        Returns:
            List of (section_text, similarity_score) tuples
        """
        if not self._is_loaded:
            self.load_model()

        # Split text into sections (paragraphs)
        sections = [s.strip() for s in text.split('\n\n') if s.strip()]

        if not sections:
            sections = [s.strip() for s in text.split('\n') if s.strip()]

        if not sections:
            return [(text[:500], self.compute_similarity(text, reference))]

        # Compute similarity for each section
        similarities = []
        batch_size = 32

        for i in range(0, len(sections), batch_size):
            batch = sections[i:i + batch_size]
            batch_embeddings = self.embed_text(batch)
            ref_embedding = self.embed_text([reference])

            batch_sims = cosine_similarity(batch_embeddings, ref_embedding).flatten()
            similarities.extend([(sec, float(sim)) for sec, sim in zip(batch, batch_sims)])

        # Sort by similarity and return top n
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:n]

    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by the model."""
        if not self._is_loaded:
            self.load_model()

        test_embedding = self.embed_text(["test"])
        return test_embedding.shape[1]


# Global instance for reuse
_embedding_engine = None


def get_embedding_engine() -> EmbeddingEngine:
    """Get or create the global embedding engine instance."""
    global _embedding_engine
    if _embedding_engine is None:
        _embedding_engine = EmbeddingEngine()
    return _embedding_engine