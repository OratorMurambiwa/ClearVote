"""Local-only fixture providers for the packaged browser regression."""

import os

if os.getenv("CLEARVOTE_BROWSER_FIXTURES") != "1" or os.getenv("CLEARVOTE_ENV") == "production":
    raise RuntimeError("Browser fixture mode requires an explicit local opt-in.")
if os.getenv("CLEARVOTE_ENABLE_MOCK_ANALYSIS") == "1":
    raise RuntimeError("The browser fixture must exercise evidence mode.")

from backend.app.main import app
from backend.app.models.FactCheckReview import FactCheckReview
from backend.app.routes.AnalyzeRoute import analysis_service
from backend.app.services.EvidenceRouter import EvidenceRouter
from backend.app.services.FactCheckError import FactCheckError
from backend.app.services.LiveEvidenceProvider import LiveSearchResult

EXACT = "The fictional town council approved the public budget."
RELATED = "The fictional town council approved the public budget in 2027."
SUPPORT = "The town council opened the public library on Tuesday."
CONFLICT = "The town council closed the public bridge on Friday."
UNAVAILABLE = "The fictional court issued a public ruling."
SOURCE = "https://review.example/fixture"


class FixtureFactChecks:
    def __init__(self, timeout):
        pass

    def search(self, claim):
        if claim == UNAVAILABLE:
            raise FactCheckError("timeout", "Simulated provider timeout.")
        if claim in (EXACT, RELATED):
            return [FactCheckReview(EXACT, SOURCE, title="Example budget review",
                                    publisher="Fictional Review Desk", rating="Example rating",
                                    review_date="2026-10-10")]
        return []


class FixtureLiveEvidence:
    enabled = False

    def search(self, claim, deadline):
        if claim not in (SUPPORT, CONFLICT):
            return LiveSearchResult("disabled")
        return LiveSearchResult("success", ({
            "url": "https://records.example/fixture",
            "title": claim,
            "publisher": "Fictional Clerk",
            "content": "Browser fixture evidence.",
            "published_date": "2026-10-10",
        },))


def reviewed_fixture(claim, sources, deadline):
    verdict = "SUPPORTING_EVIDENCE" if claim == SUPPORT else "CONFLICTING_EVIDENCE"
    return verdict, [row.url for row in sources]


analysis_service.pipeline.router = EvidenceRouter(google=FixtureFactChecks, live=FixtureLiveEvidence())
analysis_service.pipeline.reviewed_evidence = reviewed_fixture


@app.get("/browser-fixture")
def fixture_mode():
    return {"provider": "local-fixtures-only"}
