import hashlib
import sqlite3
from datetime import datetime, UTC
from pathlib import Path
from typing import Optional

from cache.freshness_policy import FreshnessPolicy
from cache.versioning import VersionConfig


class ExactCache:
    """
    SQLite-backed exact cache.

    Responsibilities:
    - Deterministic query hashing
    - Version-bound cache storage
    - TTL enforcement
    - Freshness validation
    """

    def __init__(
        self,
        db_path: str,
        version_config: VersionConfig,
        freshness_policy: FreshnessPolicy,
    ) -> None:
        self.db_path = Path(db_path)
        self.version_config = version_config
        self.freshness_policy = freshness_policy
        self._initialize_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _initialize_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS exact_cache (
                    query_hash TEXT NOT NULL,
                    version_key TEXT NOT NULL,
                    response TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    ttl INTEGER,
                    PRIMARY KEY (query_hash, version_key)
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_created_at ON exact_cache(created_at)"
            )

    def _normalize_query(self, query: str) -> str:
        """
        Normalizes query to avoid cache misses due to casing/whitespace.
        """
        return " ".join(query.strip().lower().split())

    def _hash_query(self, query: str) -> str:
        normalized = " ".join(query.strip().lower().split())
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def get(self, query: str) -> Optional[str]:
        """
        Retrieves cached response if exists and fresh.
        """
        query_hash = self._hash_query(query)
        version_key = self.version_config.composite_key()

        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT response, created_at, ttl
                FROM exact_cache
                WHERE query_hash = ? AND version_key = ?
                """,
                (query_hash, version_key),
            )
            row = cursor.fetchone()

        if not row:
            return None

        response, created_at_str, ttl = row
        created_at = datetime.fromisoformat(created_at_str)

        if not self.freshness_policy.is_fresh(created_at, ttl):
            return None

        return response

    def set(self, query: str, response: str) -> None:
        """
        Stores response with computed TTL and version binding.
        """
        query_hash = self._hash_query(query)
        version_key = self.version_config.composite_key()
        ttl = self.freshness_policy.determine_ttl(query)
        created_at = datetime.now(UTC).isoformat()

        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO exact_cache
                (query_hash, version_key, response, created_at, ttl)
                VALUES (?, ?, ?, ?, ?)
                """,
                (query_hash, version_key, response, created_at, ttl),
            )

    def delete(self, query: str) -> None:
        """
        Removes a specific query from cache.
        """
        query_hash = self._hash_query(query)
        version_key = self.version_config.composite_key()

        with self._connect() as conn:
            conn.execute(
                """
                DELETE FROM exact_cache
                WHERE query_hash = ? AND version_key = ?
                """,
                (query_hash, version_key),
            )

    def clear_all(self) -> None:
        """
        Clears entire exact cache.
        """
        with self._connect() as conn:
            conn.execute("DELETE FROM exact_cache")
            