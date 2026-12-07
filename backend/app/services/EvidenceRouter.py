"""Route factual claims without confusing service failure with no evidence."""

import time
from dataclasses import dataclass

from backend.app.services.EvidenceNormalizer import fact_check, live_source, rank_sources
from backend.app.services.FactCheckError import FactCheckError
from backend.app.services.GoogleFactCheckClient import GoogleFactCheckClient


@dataclass(frozen=True)
class RetrievalOutcome:
    sources: tuple
    providers: dict[str, str]

    @property
    def available(self):
        return any(value in {"success", "empty"} for value in self.providers.values())


class EvidenceRouter:
    def __init__(self, *, google=GoogleFactCheckClient, live=None):
        self.google = google
        self.live = live

    def retrieve(self, claim, deadline):
        providers = {}
        sources = []
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return RetrievalOutcome((), {"google_fact_check": "timeout"})
        try:
            rows = self.google(timeout=min(remaining, 3)).search(claim)
            sources = rank_sources(fact_check(claim, row) for row in rows)
            providers["google_fact_check"] = "success" if sources else "empty"
        except FactCheckError as error:
            providers["google_fact_check"] = error.reason
        if any(row.match == "exact" and row.publisher for row in sources):
            return RetrievalOutcome(tuple(sources), providers)
        if self.live is not None:
            result = self.live.search(claim, deadline)
            providers["live_search"] = result.status
            sources = rank_sources([*sources, *(live_source(claim, item) for item in result.records)])
        return RetrievalOutcome(tuple(sources), providers)
