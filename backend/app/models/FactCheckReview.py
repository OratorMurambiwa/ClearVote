"""A normalized fact check returned by a third-party provider."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FactCheckReview:
    """Preserve the publisher's original wording and assessment."""

    claim: str
    url: str
    title: str | None = None
    publisher: str | None = None
    rating: str | None = None
    claim_date: str | None = None
    review_date: str | None = None
