"""Mock analysis used for local development."""

from backend.app.models.AnalyzeResult import AnalyzeResult


class MockAnalysisService:
    """Return the development fixture without retrieving evidence."""

    async def analyze(self, text: str) -> AnalyzeResult:
        """Return a marked mock result for the normalized passage."""
        return AnalyzeResult(
            claim=text,
            status="NOT_ENOUGH_EVIDENCE",
            assessment="Mock result for development.",
            explanation="ClearVote has not verified this passage or retrieved any evidence.",
            sources=[],
        )
