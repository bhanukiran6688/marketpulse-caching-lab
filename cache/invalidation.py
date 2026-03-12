from cache.exact_cache import ExactCache
from metrics.tracker import MetricsTracker


class CacheInvalidationManager:
    """
    Handles cache invalidation scenarios.

    Supports:
    - Manual full invalidation
    - Targeted query invalidation
    """

    def __init__(
        self,
        exact_cache: ExactCache,
        metrics: MetricsTracker,
    ) -> None:
        self.exact_cache = exact_cache
        self.metrics = metrics

    def invalidate_query(self, query: str) -> None:
        self.exact_cache.delete(query)
        self.metrics.record_version_invalidation()

    def invalidate_all(self) -> None:
        self.exact_cache.clear_all()
        self.metrics.record_version_invalidation()
