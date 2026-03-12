from fastapi import APIRouter

from metrics.tracker import MetricsTracker


def create_dashboard_router(metrics: MetricsTracker) -> APIRouter:
    router = APIRouter()

    @router.get("/dashboard")
    def dashboard() -> dict:
        data = metrics.snapshot()

        total_hits = data["exact_hits"] + data["semantic_hits"]
        total_requests = total_hits + data["misses"]

        hit_rate = (
            (total_hits / total_requests) * 100
            if total_requests > 0
            else 0.0
        )

        return {
            "hit_rate_percent": round(hit_rate, 2),
            "exact_hits": data["exact_hits"],
            "semantic_hits": data["semantic_hits"],
            "misses": data["misses"],
            "llm_calls": data["llm_calls"],
            "wrong_reuse": data["wrong_reuse"],
            "freshness_violations": data["freshness_violations"],
            "cost_saved": data["total_cost_saved"],
            "latency_saved_ms": data["total_latency_saved_ms"],
        }

    return router
