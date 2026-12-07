"""Main FastAPI application for the ClearVote backend."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.config.ApplicationConfig import ApplicationConfig
from backend.app.routes.AnalyzeRoute import analysis_service, router
from backend.deploy import AnalysisRequestLimits


async def invalid_request(
    request: Request, exc: RequestValidationError,
) -> JSONResponse:
    """Return a safe contract error without echoing the submitted body."""
    return JSONResponse(
        status_code=422,
        content={"error": "INVALID_REQUEST", "message": "Provide a JSON string field named text."},
    )


def health_check() -> dict[str, str]:
    """Return a simple health response for local and deployed checks."""
    return {"status": "ok", "environment": ApplicationConfig.get_environment()}


def create_app() -> FastAPI:
    """Configure routes and browser access for the selected environment."""
    application = FastAPI(
        title=ApplicationConfig.APP_NAME,
        version=ApplicationConfig.APP_VERSION,
    )
    application.add_middleware(AnalysisRequestLimits)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=ApplicationConfig.get_allowed_origins(),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    application.add_exception_handler(RequestValidationError, invalid_request)
    application.add_api_route("/health", health_check, methods=["GET"])
    application.add_api_route("/ready", analysis_service.readiness, methods=["GET"])
    application.include_router(router)
    return application


app = create_app()
