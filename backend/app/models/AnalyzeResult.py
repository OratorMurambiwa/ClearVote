"""Public response schema for the analysis endpoint."""

from typing import Literal

from pydantic import BaseModel

from backend.app.models.EvidenceSource import EvidenceSource


class AnalyzeResult(BaseModel):
    """Evidence-based result defined by the shared API contract."""

    claim: str | None
    status: Literal[
        "RELEVANT_FACT_CHECK", "RELATED_FACT_CHECK", "SUPPORTING_EVIDENCE",
        "CONFLICTING_EVIDENCE", "NOT_ENOUGH_EVIDENCE", "NO_CHECKABLE_CLAIM",
        "VERIFICATION_UNAVAILABLE",
    ]
    assessment: str
    explanation: str
    sources: list[EvidenceSource]
