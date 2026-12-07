"""Normalize Google Fact Check Tools search responses."""

from datetime import date, datetime
from urllib.parse import urlsplit

from backend.app.models.FactCheckReview import FactCheckReview
from backend.app.services.FactCheckError import FactCheckError


def optional_text(value: object) -> str | None:
    """Return a non-empty provider string if present."""
    return value.strip() or None if isinstance(value, str) else None


def optional_date(value: object) -> str | None:
    """Accept an ISO date or Google's RFC 3339 timestamp."""
    text = optional_text(value)
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text).date() if "T" in text else date.fromisoformat(text)
    except ValueError:
        return None
    return parsed.isoformat()


def source_url(value: object) -> str | None:
    """Accept only absolute web URLs without user information."""
    text = optional_text(value)
    if not text or "\\" in text or any(char.isspace() or ord(char) < 32 for char in text):
        return None
    try:
        parts = urlsplit(text)
        if parts.port is not None and parts.port < 1:
            return None
        if parts.scheme in ("https", "http") and parts.hostname and parts.username is None:
            return text
    except ValueError:
        return None
    return None


def normalize_review(claim: dict, review: object, text: str) -> FactCheckReview | None:
    """Convert one provider review into the adapter's result format."""
    if not isinstance(review, dict) or not (url := source_url(review.get("url"))):
        return None
    publisher = review.get("publisher")
    if not isinstance(publisher, dict):
        publisher = {}
    return FactCheckReview(
        claim=text,
        url=url,
        title=optional_text(review.get("title")),
        publisher=optional_text(publisher.get("name")) or optional_text(publisher.get("site")),
        rating=optional_text(review.get("textualRating")),
        claim_date=optional_date(claim.get("claimDate")),
        review_date=optional_date(review.get("reviewDate")),
    )


def normalize_search(payload: object) -> list[FactCheckReview]:
    """Keep usable reviews and distinguish an unusable response from no matches."""
    if not isinstance(payload, dict) or "error" in payload:
        raise FactCheckError("malformed", "Google Fact Check returned an invalid response.")
    claims = payload.get("claims", [])
    if not isinstance(claims, list):
        raise FactCheckError("malformed", "Google Fact Check returned an invalid list of claims.")

    results, malformed = [], False
    for claim in claims:
        if not isinstance(claim, dict) or not (text := optional_text(claim.get("text"))):
            malformed = True
            continue
        reviews = claim.get("claimReview", [])
        if not isinstance(reviews, list):
            malformed = True
            continue
        for review in reviews:
            normalized = normalize_review(claim, review, text)
            if normalized:
                results.append(normalized)
            else:
                malformed = True
    if malformed and not results:
        raise FactCheckError("malformed", "Google Fact Check returned no usable review records.")
    return results
