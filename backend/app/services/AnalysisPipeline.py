"""Attribution-first analysis with conservative evidence assessment."""

from backend.app.AnalyzeRequestPreprocessor import AnalyzeRequestPreprocessor
from backend.app.services.ClaimSelector import select_claim

MESSAGES = {
    "NO_CHECKABLE_CLAIM": ("No checkable civic claim was selected.", "ClearVote needs a short public factual assertion."),
    "RELEVANT_FACT_CHECK": ("An attributed fact check matches the claim.", "Review the original publisher’s assessment and scope."),
    "RELATED_FACT_CHECK": ("A related fact check was found.", "It addresses a different claim or scope. Its assessment does not apply here."),
    "SUPPORTING_EVIDENCE": ("The reviewed evidence supports the scoped claim.", "Read the attributed sources and their applicable dates."),
    "CONFLICTING_EVIDENCE": ("Reviewed evidence conflicts with the claim or sources disagree.", "The result depends on the scope and independence of the cited sources."),
    "NOT_ENOUGH_EVIDENCE": ("There is not enough evidence to assess this claim.", "ClearVote could not establish support or contradiction from the available sources."),
    "VERIFICATION_UNAVAILABLE": ("Evidence verification is unavailable.", "Try again when the evidence service is available."),
}


class AnalysisPipeline:
    """Analyze untrusted content using source reviews and optional trusted adjudication."""

    def __init__(self, router, *, reviewed_evidence=None, advisory=None):
        self.router = router
        self.reviewed_evidence = reviewed_evidence
        self.advisory = advisory

    def analyze(self, passage, deadline):
        claim = select_claim(AnalyzeRequestPreprocessor.preprocess_text(passage))
        if claim is None:
            return self._result(None, "NO_CHECKABLE_CLAIM", ())
        outcome = self.router.retrieve(claim, deadline)
        exact = [row for row in outcome.sources if row.match == "exact" and row.publisher]
        if exact:
            return self._result(claim, "RELEVANT_FACT_CHECK", exact, include_rating=True)

        related_reviews = [
            row for row in outcome.sources if row.match in {"exact", "related"} and row.reviewed_claim
        ]
        candidates = [row for row in outcome.sources if row.match == "related" and not row.reviewed_claim]
        if self.reviewed_evidence and candidates:
            # The adjudicator must independently verify scope, freshness and provenance.
            # A classifier or a similarity score cannot populate this interface.
            verdict, verified_urls = self.reviewed_evidence(claim, candidates, deadline)
            approved = [row for row in candidates if row.url in verified_urls]
            if approved and verdict in {"SUPPORTING_EVIDENCE", "CONFLICTING_EVIDENCE"}:
                return self._result(claim, verdict, approved)
        if related_reviews:
            return self._result(claim, "RELATED_FACT_CHECK", related_reviews)
        if self.advisory and candidates:
            candidates = self.advisory.rank(claim, candidates, deadline)
        status = "NOT_ENOUGH_EVIDENCE" if outcome.available else "VERIFICATION_UNAVAILABLE"
        return self._result(claim, status, candidates)

    @staticmethod
    def _result(claim, status, records, *, include_rating=False):
        assessment, explanation = MESSAGES[status]
        sources = []
        for row in records[:5]:
            snippet = (
                "Publisher’s original rating: " + row.rating if include_rating and row.rating
                else None if row.reviewed_claim else row.snippet
            )
            sources.append({
                "title": row.title, "publisher": row.publisher,
                "url": row.url, "published_date": row.published_date, "snippet": snippet,
            })
        return {"claim": claim, "status": status, "assessment": assessment,
                "explanation": explanation, "sources": sources}
