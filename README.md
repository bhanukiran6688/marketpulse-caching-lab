# MarketPulse --- Real-Time AI Market Insights API

MarketPulse is a production-style AI insights API focused on **advanced
caching strategies in freshness-sensitive domains**.

It demonstrates practical agentic decision-making around: - Exact
caching - Semantic caching (FAISS + embeddings) - Freshness-aware
policies - Cost-aware semantic gating - Version-bound cache keys -
Manual invalidation - Observability & metrics tracking

------------------------------------------------------------------------

# Architecture Overview

User Query\
→ Freshness Policy\
→ Exact Cache (SQLite)\
→ Semantic Cache (FAISS + SQLite metadata)\
→ Cost Policy Decision\
→ LLM Fallback (Simulated)\
→ Store + Metrics Update

------------------------------------------------------------------------

# Implemented Agentic Features

## 1. Exact Cache (Deterministic Reuse)

-   Query normalization
-   SHA-256 hashing
-   Version-bound composite key (model + prompt + policy)
-   TTL enforcement
-   SQLite persistence
-   Manual invalidation

## 2. Semantic Cache (Near-Duplicate Reuse)

-   SentenceTransformer embeddings (`all-MiniLM-L6-v2`)
-   FAISS `IndexFlatIP` (cosine similarity via normalized vectors)
-   ID mapping via `IndexIDMap`
-   Similarity threshold policy
-   Freshness validation before reuse
-   SQLite metadata storage

## 3. Freshness-Aware Policy Engine

-   Regex-based time intent detection
-   Dynamic TTL assignment:
    -   Latest → 24h
    -   This week → 7 days
    -   Historical → no expiry
    -   Default → 3 days
-   Expiration validation on every lookup

## 4. Cost-Aware Decision Engine

-   Volatility-sensitive threshold adjustment
-   High-volatility keywords (NVIDIA, Tesla, Fed, Inflation)
-   Conservative semantic reuse for volatile entities
-   Cost saved tracking
-   Latency saved tracking

## 5. Version Binding

Cache key includes: - Model version - Prompt version - Policy version

Changing versions invalidates reuse deterministically.

## 6. Cache Invalidation

Endpoints: - `/invalidate/query` - `/invalidate/all`

## 7. Observability & Metrics

Tracked: - Exact hits - Semantic hits - Misses - LLM calls - Cost
saved - Latency saved - Freshness violations - Version invalidations

Endpoints: - `/metrics` - `/dashboard`

------------------------------------------------------------------------

# Project Structure

    marketpulse-caching-lab/
      app/
        api.py
        service.py

      cache/
        exact_cache.py
        semantic_cache.py
        freshness_policy.py
        versioning.py
        cost_policy.py
        invalidation.py

      embeddings/
        embedder.py
        vector_store.py

      metrics/
        tracker.py
        dashboard.py

      db/
        exact_cache.db
        semantic_cache.db

------------------------------------------------------------------------

# Installation

``` bash
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate       # Windows

pip install fastapi uvicorn faiss-cpu sentence-transformers numpy
```

------------------------------------------------------------------------

# Run Server

``` bash
uvicorn app.api:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

------------------------------------------------------------------------

# API Endpoints

  Method   Endpoint            Purpose
  -------- ------------------- ---------------------------
  POST     /query              Submit query
  GET      /metrics            Raw metrics
  GET      /dashboard          Aggregated metrics
  POST     /invalidate/query   Invalidate specific query
  POST     /invalidate/all     Clear entire cache

------------------------------------------------------------------------

# MarketPulse — Testing & Usage Guide

## 1️⃣ Installation

### Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows
```

### Install Dependencies

```bash
pip install fastapi uvicorn faiss-cpu sentence-transformers numpy
```

---

## 2️⃣ Start the API Server

From project root:

```bash
uvicorn app.api:app --reload
```

Server will run at:

```
http://127.0.0.1:8000
```

Swagger UI available at:

```
http://127.0.0.1:8000/docs
```

---

# 3️⃣ API Endpoints

| Method | Endpoint            | Purpose                   |
|--------|---------------------|---------------------------|
| POST   | `/query`            | Submit market query       |
| GET    | `/metrics`          | Raw metrics snapshot      |
| GET    | `/dashboard`        | Aggregated metrics view   |
| POST   | `/invalidate/query` | Invalidate specific query |
| POST   | `/invalidate/all`   | Clear entire cache        |

---

# 4️⃣ Query Testing

## Endpoint

```
POST /query
```

## Request Body Format

```json
{
  "query": "What changed for NVIDIA this week?"
}
```

## Example cURL

```bash
curl -X POST "http://127.0.0.1:8000/query" \
-H "Content-Type: application/json" \
-d '{"query": "What changed for NVIDIA this week?"}'
```

---

## Sample Response (First Time — LLM Call)

```json
{
  "response": "[Model: local-minilm-v1] Insight generated at 2026-02-23T14:20:10.221193 for query: 'What changed for NVIDIA this week?'"
}
```

Metrics impact:

* miss += 1
* llm_calls += 1

---

## Sample Response (Second Time — Exact Cache Hit)

Send same query again:

```json
{
  "query": "What changed for NVIDIA this week?"
}
```

Response:

```json
{
  "response": "[Model: local-minilm-v1] Insight generated at 2026-02-23T14:20:10.221193 for query: 'What changed for NVIDIA this week?'"
}
```

Metrics impact:

* exact_hits += 1
* cost_saved increases
* latency_saved increases

---

## Semantic Cache Test

### First Query

```json
{
  "query": "What changed for NVIDIA this week?"
}
```

### Similar Query

```json
{
  "query": "Summarize NVIDIA updates in the last 7 days"
}
```

If similarity threshold is met:

* semantic_hits += 1
* No new LLM call

If below threshold:

* New LLM call occurs

wrong_reuse reserved for future drift validation logic.
---

# 5️⃣ Metrics Testing

## Raw Metrics

```
GET /metrics
```

Example Response:

```json
{
  "exact_hits": 2,
  "semantic_hits": 1,
  "misses": 3,
  "llm_calls": 3,
  "wrong_reuse": 0,
  "freshness_violations": 0,
  "version_invalidations": 0,
  "total_cost_saved": 0.055,
  "total_latency_saved_ms": 32.48
}
```

---

## Dashboard View

```
GET /dashboard
```

Example Response:

```json
{
  "hit_rate_percent": 50.0,
  "exact_hits": 2,
  "semantic_hits": 1,
  "misses": 3,
  "llm_calls": 3,
  "wrong_reuse": 0,
  "freshness_violations": 0,
  "cost_saved": 0.055,
  "latency_saved_ms": 32.48
}
```

---

# 6️⃣ Freshness Policy Testing

### Test "Latest" Query

```json
{
  "query": "Latest update on inflation"
}
```

TTL applied: 24 hours

To test expiration:

* Manually modify DB timestamp
* Or reduce TTL temporarily in `FreshnessPolicy`

---

# 7️⃣ Invalidation Testing

## Invalidate Specific Query

```
POST /invalidate/query
```

```json
{
  "query": "What changed for NVIDIA this week?"
}
```

Expected:

```json
{
  "status": "query invalidated"
}
```

Next call → triggers LLM again.

---

## Clear Entire Cache

```
POST /invalidate/all
```

Response:

```json
{
  "status": "all cache cleared"
}
```

All future queries → fresh generation.

---

# 8️⃣ Cost-Aware Behavior Testing

High volatility terms:

* NVIDIA
* Tesla
* Fed
* Inflation

For these:

* Higher semantic threshold applied
* Harder to reuse semantically

Test:

```json
{
  "query": "Latest Fed policy update"
}
```

Then:

```json
{
  "query": "Recent Federal Reserve policy news"
}
```

Observe whether semantic reuse occurs.

---

# 9️⃣ Database Files

Located in:

```text
marketpulse-caching-lab/db/
```

Files:

* `exact_cache.db`
* `semantic_cache.db`

You can inspect with:

```bash
sqlite3 exact_cache.db
```

---

# 🔟 Expected Behavioral Summary

| Scenario                | Expected Behavior                 |
|-------------------------|-----------------------------------|
| First unique query      | LLM call                          |
| Same query repeat       | Exact cache hit                   |
| Slightly modified query | Semantic hit (if similarity high) |
| High volatility query   | Harder semantic reuse             |
| Expired TTL             | Forced regeneration               |
| Version change          | Cache invalidation                |

---

# Production Behavior Notes

* Semantic vectors are in-memory only.
* Restart clears FAISS index.
* Exact cache persists.
* Metrics reset on restart.

---

# Recommended Manual Test Flow

1. Start server
2. Send 5 unique queries
3. Repeat same queries
4. Send rephrased queries
5. Check `/metrics`
6. Invalidate one query
7. Call it again
8. Check `/dashboard`

You should observe:

* Increasing hit rate
* Decreasing LLM calls
* Cost saved accumulation

---