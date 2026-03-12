from dataclasses import dataclass


@dataclass
class MetricsTracker:
    """
    Tracks caching performance and system metrics.
    """

    exact_hits: int = 0
    semantic_hits: int = 0
    misses: int = 0
    llm_calls: int = 0
    wrong_reuse: int = 0
    freshness_violations: int = 0
    version_invalidations: int = 0
    total_cost_saved: float = 0.0
    total_latency_saved_ms: float = 0.0

    def record_exact_hit(self) -> None:
        self.exact_hits += 1

    def record_semantic_hit(self) -> None:
        self.semantic_hits += 1

    def record_miss(self) -> None:
        self.misses += 1

    def record_llm_call(self) -> None:
        self.llm_calls += 1

    def record_wrong_reuse(self) -> None:
        self.wrong_reuse += 1

    def record_freshness_violation(self) -> None:
        self.freshness_violations += 1

    def record_version_invalidation(self) -> None:
        self.version_invalidations += 1

    def add_cost_saved(self, amount: float) -> None:
        self.total_cost_saved += amount

    def add_latency_saved(self, ms: float) -> None:
        self.total_latency_saved_ms += ms

    def snapshot(self) -> dict:
        return {
            "exact_hits": self.exact_hits,
            "semantic_hits": self.semantic_hits,
            "misses": self.misses,
            "llm_calls": self.llm_calls,
            "wrong_reuse": self.wrong_reuse,
            "freshness_violations": self.freshness_violations,
            "version_invalidations": self.version_invalidations,
            "total_cost_saved": self.total_cost_saved,
            "total_latency_saved_ms": self.total_latency_saved_ms,
        }
