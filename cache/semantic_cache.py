from datetime import datetime, UTC
from typing import Optional

from cache.freshness_policy import FreshnessPolicy
from embeddings.embedder import Embedder
from embeddings.vector_store import VectorStore


class SemanticCache:
    """
    Semantic cache built on:
    - SentenceTransformer embeddings
    - FAISS similarity search
    - Freshness validation
    """

    def __init__(
        self,
        vector_store: VectorStore,
        embedder: Embedder,
        freshness_policy: FreshnessPolicy,
        similarity_threshold: float = 0.75
    ) -> None:
        self.vector_store = vector_store
        self.embedder = embedder
        self.freshness_policy = freshness_policy
        self.similarity_threshold = similarity_threshold

    def get(self, query: str) -> Optional[str]:
        vector = self.embedder.embed(query)

        result = self.vector_store.search(
            vector=vector,
            threshold=self.similarity_threshold,
        )

        if not result:
            return None

        response, created_at_str, ttl, score = result
        created_at = datetime.fromisoformat(created_at_str)

        if not self.freshness_policy.is_fresh(created_at, ttl):
            return None

        return response

    def set(self, query: str, response: str) -> None:
        vector = self.embedder.embed(query)
        ttl = self.freshness_policy.determine_ttl(query)
        created_at = datetime.now(UTC).isoformat()

        self.vector_store.add(
            vector=vector,
            response=response,
            created_at=created_at,
            ttl=ttl,
        )
