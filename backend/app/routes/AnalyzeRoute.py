"""Development-only contract-compliant analysis route."""

import asyncio

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.app.AnalyzeRequestPreprocessor import (
    AnalyzeRequestPreprocessor, TextTooLongError,
)
from backend.app.config.ApplicationConfig import ApplicationConfig
from backend.app.models.AnalyzeRequest import AnalyzeRequest
from backend.app.models.AnalyzeResult import AnalyzeResult
from backend.app.services.MockAnalysisService import MockAnalysisService

router = APIRouter()
analysis_service = MockAnalysisService()


@router.post("/analyze", response_model=AnalyzeResult)
async def analyze(request: AnalyzeRequest) -> AnalyzeResult | JSONResponse:
    """Validate the passage and enforce a deadline on analysis."""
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

    try:
        return await asyncio.wait_for(
            analysis_service.analyze(text), timeout=ApplicationConfig.get_analysis_timeout()
        )
    except TimeoutError:
        return JSONResponse(status_code=504, content={
            "error": "SERVICE_UNAVAILABLE",
            "message": "Analysis timed out. Try again later.",
        })
    except Exception:
        return JSONResponse(status_code=500, content={
            "error": "ANALYSIS_FAILED",
            "message": "ClearVote could not complete this analysis.",
        })
