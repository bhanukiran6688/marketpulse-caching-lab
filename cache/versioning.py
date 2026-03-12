from dataclasses import dataclass


@dataclass(frozen=True)
class VersionConfig:
    """
    Holds version bindings used in cache key construction.

    Version binding ensures that:
    - Model changes invalidate old cache
    - Prompt template updates invalidate old cache
    - Freshness logic changes invalidate old cache
    """

    model_version: str
    prompt_version: str
    policy_version: str

    def composite_key(self) -> str:
        """
        Returns a composite version key used in cache entries.
        """
        return (
            f"{self.model_version}|"
            f"{self.prompt_version}|"
            f"{self.policy_version}"
        )
