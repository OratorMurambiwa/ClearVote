"""Development-only contract-compliant analysis route."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.app.AnalyzeRequestPreprocessor import (
    AnalyzeRequestPreprocessor, TextTooLongError,
)
from backend.app.models.AnalyzeRequest import AnalyzeRequest
from backend.app.models.AnalyzeResult import AnalyzeResult

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResult)
async def analyze(request: AnalyzeRequest) -> AnalyzeResult | JSONResponse:
    """Validate the passage and return a clearly marked mock result."""
    try:
        text = AnalyzeRequestPreprocessor.preprocess_text(request.text)
    except TextTooLongError as exc:
        return JSONResponse(
            status_code=413, content={"error": "TEXT_TOO_LONG", "message": str(exc)}
        )
    except ValueError as exc:
        return JSONResponse(
            status_code=422, content={"error": "INVALID_REQUEST", "message": str(exc)}
        )

    return AnalyzeResult(
        claim=text,
        status="NOT_ENOUGH_EVIDENCE",
        assessment="Mock result for development.",
        explanation="ClearVote has not verified this passage or retrieved any evidence.",
        sources=[],
    )
