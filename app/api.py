from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from cache.cost_policy import CostPolicy
from cache.exact_cache import ExactCache
from cache.freshness_policy import FreshnessPolicy
from cache.invalidation import CacheInvalidationManager
from cache.semantic_cache import SemanticCache
from cache.versioning import VersionConfig
from embeddings.embedder import Embedder
from embeddings.vector_store import VectorStore
from metrics.tracker import MetricsTracker
from app.service import MarketInsightService
from metrics.dashboard import create_dashboard_router


BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "db"
DB_DIR.mkdir(exist_ok=True)

EXACT_DB_PATH = str(DB_DIR / "exact_cache.db")
SEMANTIC_DB_PATH = str(DB_DIR / "semantic_cache.db")
print("Exact DB path:", EXACT_DB_PATH)

app = FastAPI(title="MarketPulse AI Insights API")


# --- Initialize Core Components ---

version_config = VersionConfig(
    model_version="local-minilm-v1",
    prompt_version="v1",
    policy_version="freshness_v1",
)

freshness_policy = FreshnessPolicy()
metrics = MetricsTracker()

exact_cache = ExactCache(
    db_path=EXACT_DB_PATH,
    version_config=version_config,
    freshness_policy=freshness_policy,
)

embedder = Embedder()
vector_store = VectorStore(
    db_path=SEMANTIC_DB_PATH,
    dimension=384,
)

semantic_cache = SemanticCache(
    vector_store=vector_store,
    embedder=embedder,
    freshness_policy=freshness_policy,
)

cost_policy = CostPolicy()

service = MarketInsightService(
    exact_cache=exact_cache,
    semantic_cache=semantic_cache,
    cost_policy=cost_policy,
    version_config=version_config,
    metrics=metrics,
)

invalidation_manager = CacheInvalidationManager(
    exact_cache=exact_cache,
    metrics=metrics,
)


# --- Request Models ---


class QueryRequest(BaseModel):
    query: str


# --- Endpoints ---


@app.post("/query")
def query_endpoint(request: QueryRequest) -> dict:
    response = service.process_query(request.query)
    return {"response": response}


@app.get("/metrics")
def metrics_endpoint() -> dict:
    return metrics.snapshot()


@app.post("/invalidate/query")
def invalidate_query(request: QueryRequest) -> dict:
    invalidation_manager.invalidate_query(request.query)
    return {"status": "query invalidated"}


@app.post("/invalidate/all")
def invalidate_all() -> dict:
    invalidation_manager.invalidate_all()
    return {"status": "all cache cleared"}


app.include_router(create_dashboard_router(metrics))
