import re
from datetime import datetime, UTC, timedelta
from typing import Optional


class FreshnessPolicy:
    """
    Determines freshness requirements based on query content.

    The policy enforces different TTL windows depending on
    detected temporal intent in the user query.
    """

    LATEST_PATTERN = re.compile(r"\b(latest|today|recent|now)\b", re.IGNORECASE)
    WEEK_PATTERN = re.compile(r"\b(this week|last 7 days)\b", re.IGNORECASE)
    HISTORICAL_PATTERN = re.compile(r"\b(historical|trend|since|past years)\b", re.IGNORECASE)

    def determine_ttl(self, query: str) -> Optional[int]:
        """
        Returns TTL (in seconds) based on query type.
        None means no freshness constraint.
        """
        if self.LATEST_PATTERN.search(query):
            return 24 * 60 * 60  # 24 hours

        if self.WEEK_PATTERN.search(query):
            return 7 * 24 * 60 * 60  # 7 days

        if self.HISTORICAL_PATTERN.search(query):
            return None

        # Default moderate TTL
        return 3 * 24 * 60 * 60  # 3 days

    def is_fresh(self, timestamp: datetime, ttl: Optional[int]) -> bool:
        """
        Validates whether a cached entry is still fresh.
        """
        if ttl is None:
            return True

        expiration = timestamp + timedelta(seconds=ttl)
        return datetime.now(UTC) <= expiration
