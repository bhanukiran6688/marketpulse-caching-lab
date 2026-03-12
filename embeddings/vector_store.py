import sqlite3
from pathlib import Path
from typing import Optional, Tuple

import faiss
import numpy as np


class VectorStore:
    """
    FAISS vector store using IndexIDMap + cosine similarity.
    """

    def __init__(self, db_path: str, dimension: int = 384) -> None:
        self.db_path = Path(db_path)
        self.dimension = dimension

        base_index = faiss.IndexFlatIP(dimension)
        self.index = faiss.IndexIDMap(base_index)

        self._initialize_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _initialize_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS semantic_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    response TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    ttl INTEGER
                )
                """
            )

    def add(
        self,
        vector: np.ndarray,
        response: str,
        created_at: str,
        ttl: Optional[int],
    ) -> None:
        vector = vector.astype("float32").reshape(1, -1)

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO semantic_cache (response, created_at, ttl)
                VALUES (?, ?, ?)
                """,
                (response, created_at, ttl),
            )
            row_id = cursor.lastrowid

        ids = np.array([row_id], dtype="int64")

        # IDE may warn — runtime is correct
        self.index.add_with_ids(vector, ids)  # type: ignore

    def search(
        self,
        vector: np.ndarray,
        threshold: float,
    ) -> Optional[Tuple[str, str, Optional[int], float]]:
        if self.index.ntotal == 0:
            return None

        vector = vector.astype("float32").reshape(1, -1)

        scores, ids = self.index.search(vector, 1)  # type: ignore

        score = float(scores[0][0])
        row_id = int(ids[0][0])

        if row_id == -1 or score < threshold:
            return None

        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT response, created_at, ttl
                FROM semantic_cache
                WHERE id = ?
                """,
                (row_id,),
            )
            row = cursor.fetchone()

        if not row:
            return None

        response, created_at, ttl = row
        return response, created_at, ttl, score
