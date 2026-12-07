"""Normalize and conservatively match evidence without transferring ratings."""

import re
from dataclasses import dataclass, replace
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


@dataclass(frozen=True)
class NormalizedEvidence:
    url: str
    title: str | None
    publisher: str | None
    published_date: str | None
    snippet: str | None
    provenance: tuple[str, ...]
    reviewed_claim: str | None = None
    rating: str | None = None
    match: str = "unrelated"
    claim_date: str | None = None


def clean(value, limit=500):
    return " ".join(value.split())[:limit] or None if isinstance(value, str) else None


def safe_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value) or "\\" in value:
        return None
    try:
        parts = urlsplit(value)
        if (parts.scheme not in {"http", "https"} or not parts.hostname or
                parts.username is not None or parts.port == 0):
            return None
    except ValueError:
        return None
    return urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, ""))


def normalized_date(value):
    try:
        return date.fromisoformat(value[:10]).isoformat() if isinstance(value, str) else None
    except ValueError:
        return None


def words(value):
    return re.findall(r"[\w]+(?:[.'’%-][\w]+)*%?", (value or "").casefold())


def overlap(left, right):
    a, b = set(words(left)), set(words(right))
    return len(a & b) / len(a | b) if a and b else 0


def claim_match(claim, reviewed):
    if not reviewed:
        return "unrelated"
    # Preserve operators, punctuation inside figures, dates, identifiers and negation.
    normalized = lambda value: " ".join(value.casefold().split()).rstrip(".")
    if normalized(claim) == normalized(reviewed):
        return "exact"
    return "related" if overlap(claim, reviewed) >= .45 else "unrelated"


def fact_check(claim, review):
    url = safe_url(review.url)
    reviewed = clean(review.claim, 2_000)
    if not url or not reviewed:
        return None
    match = claim_match(claim, review.claim)
    if match == "exact" and re.search(r"\b(?:today|yesterday|currently|last year|this year)\b", claim, re.I):
        match = "related"
    return NormalizedEvidence(url, clean(review.title), clean(review.publisher),
                              normalized_date(review.review_date), None, ("google_fact_check",),
                              reviewed, clean(review.rating), match, normalized_date(review.claim_date))


def live_source(claim, row):
    url = safe_url(row.get("url"))
    title, snippet = clean(row.get("title")), clean(row.get("content"), 800)
    if not url or not (title or snippet):
        return None
    match = "related" if overlap(claim, (title or "") + " " + (snippet or "")) >= .25 else "unrelated"
    return NormalizedEvidence(url, title, clean(row.get("publisher")) or urlsplit(url).hostname,
                              normalized_date(row.get("published_date")), snippet, ("live_search",),
                              match=match)


def identity(url):
    parts = urlsplit(url)
    query = sorted((key, value) for key, value in parse_qsl(parts.query)
                   if not key.lower().startswith("utm_") and key.lower() not in {"fbclid", "gclid"})
    return parts.hostname.lower(), parts.port, parts.path.rstrip("/"), urlencode(query)


def rank_sources(records):
    """Prefer matches, attribution and timestamps; never infer publisher credibility."""
    rank = {"exact": 2, "related": 1, "unrelated": 0}
    ordered = sorted((record for record in records if record is not None), key=lambda row: (
        rank[row.match], bool(row.reviewed_claim and row.publisher), row.published_date or "",
    ), reverse=True)
    retained = []
    for row in ordered:
        for i, existing in enumerate(retained):
            copied = (row.snippet and existing.snippet and len(words(row.snippet)) >= 12
                      and words(row.snippet) == words(existing.snippet))
            contradictory = ((row.rating or "").casefold() != (existing.rating or "").casefold()
                             and row.rating and existing.rating)
            if (identity(row.url) == identity(existing.url) or copied) and not contradictory:
                retained[i] = replace(existing, provenance=tuple(dict.fromkeys(existing.provenance + row.provenance)))
                break
        else:
            retained.append(row)
    return retained
