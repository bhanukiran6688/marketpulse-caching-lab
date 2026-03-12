import time
from datetime import datetime, UTC
from typing import Optional

from cache.cost_policy import CostPolicy
from cache.exact_cache import ExactCache
from cache.semantic_cache import SemanticCache
from cache.versioning import VersionConfig
from metrics.tracker import MetricsTracker


class MarketInsightService:
    """
    Core orchestration service.

    Flow:
        1. Exact cache lookup
        2. Semantic cache lookup
        3. Cost-aware decision
        4. LLM fallback
        5. Store in caches
        6. Metrics tracking
    """

    def __init__(
        self,
        exact_cache: ExactCache,
        semantic_cache: SemanticCache,
        cost_policy: CostPolicy,
        version_config: VersionConfig,
        metrics: MetricsTracker,
    ) -> None:
        self.exact_cache = exact_cache
        self.semantic_cache = semantic_cache
        self.cost_policy = cost_policy
        self.version_config = version_config
        self.metrics = metrics

    def process_query(self, query: str) -> str:
        start_time = time.time()

        # 1️⃣ Exact cache check
        exact_hit = self.exact_cache.get(query)
        if exact_hit:
            self.metrics.record_exact_hit()
            self._record_latency(start_time)
            self.metrics.add_cost_saved(0.02)
            return exact_hit

        # 2️⃣ Semantic cache check
        semantic_response, similarity_score = self._semantic_lookup(query)

        if semantic_response:
            self.metrics.record_semantic_hit()
            self._record_latency(start_time)
            self.metrics.add_cost_saved(0.015)
            return semantic_response

        # 3️⃣ Miss → LLM call
        self.metrics.record_miss()
        response = self._call_llm(query)
        self.metrics.record_llm_call()

        # 4️⃣ Store in both caches
        self.exact_cache.set(query, response)
        self.semantic_cache.set(query, response)

        return response

    def _semantic_lookup(
        self,
        query: str,
    ) -> tuple[Optional[str], float]:
        vector = self.semantic_cache.embedder.embed(query)

        result = self.semantic_cache.vector_store.search(
            vector=vector,
            threshold=0.0,
        )

        if not result:
            return None, 0.0

        response, created_at_str, ttl, score = result

        created_at = datetime.fromisoformat(created_at_str)
        if not self.semantic_cache.freshness_policy.is_fresh(
            created_at, ttl
        ):
            self.metrics.record_freshness_violation()
            return None, score

        if not self.cost_policy.semantic_allowed(score, query):
            return None, score

        return response, score

    def _call_llm(self, query: str) -> str:
        """
        Simulated LLM call.

        In production this would:
        - Call OpenAI / Anthropic
        - Inject prompt template
        - Bind model version
        - Track token usage
        """

        return (
            f"[Model: {self.version_config.model_version}] "
            f"Insight generated at {datetime.now(UTC).isoformat()} "
            f"for query: '{query}'"
        )

    def _record_latency(self, start_time: float) -> None:
        latency_ms = (time.time() - start_time) * 1000
        self.metrics.add_latency_saved(latency_ms)
