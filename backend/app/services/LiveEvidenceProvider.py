"""Contract for optional live evidence providers."""

from dataclasses import dataclass
from typing import Literal, Protocol


@dataclass(frozen=True)
class LiveSearchResult:
    """A completed empty search is distinct from an unavailable service."""

    status: Literal["success", "empty", "disabled", "not_configured", "authentication",
                    "rate_limit", "timeout", "malformed", "unavailable"]
    records: tuple[dict, ...] = ()


class LiveEvidenceProvider(Protocol):
    """A provider obeys a caller-supplied monotonic deadline."""

    def search(self, claim: str, deadline: float) -> LiveSearchResult:
        ...
