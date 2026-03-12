class CostPolicy:
    """
    Determines whether semantic reuse is acceptable
    based on similarity score and volatility sensitivity.

    This simulates cost-aware and risk-aware decisions.
    """

    def __init__(
        self,
        base_similarity_threshold: float = 0.75,
        high_volatility_threshold: float = 0.92,
    ) -> None:
        self.base_similarity_threshold = base_similarity_threshold
        self.high_volatility_threshold = high_volatility_threshold
	    

    def semantic_allowed(
        self,
        similarity_score: float,
        query: str,
    ) -> bool:
        """
        Determines if semantic reuse is safe enough.
        """
        keywords = ["nvidia", "tesla", "fed", "inflation"]
        lowered = query.lower()
        is_high_volatility = any(k in lowered for k in keywords)
        if is_high_volatility:
            return similarity_score >= self.high_volatility_threshold

        return similarity_score >= self.base_similarity_threshold
    