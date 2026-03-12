from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer


class Embedder:
    """
    Local embedding model wrapper using sentence-transformers.

    Model:
        all-MiniLM-L6-v2 (384 dimensions, CPU-friendly)

    This class:
    - Loads model once
    - Normalizes embeddings for cosine similarity
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self.model = SentenceTransformer(model_name)

    def embed(self, text: str) -> np.ndarray:
        vector = self.model.encode(text, convert_to_numpy=True)
        return self._normalize(vector)

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        vectors = self.model.encode(texts, convert_to_numpy=True)
        return self._normalize_batch(vectors)

    def _normalize(self, vector: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(vector)
        return vector if norm == 0 else vector / norm

    def _normalize_batch(self, vectors: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return vectors / norms
