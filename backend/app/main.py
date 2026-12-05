"""Main FastAPI application for the ClearVote backend."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.app.config.ApplicationConfig import ApplicationConfig
from backend.app.routes.AnalyzeRoute import router


app = FastAPI(
    title=ApplicationConfig.APP_NAME,
    version=ApplicationConfig.APP_VERSION,
)
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def invalid_request(
    request: Request, exc: RequestValidationError,
) -> JSONResponse:
    """Return a safe contract error without echoing the submitted body."""
    return JSONResponse(
        status_code=422,
        content={"error": "INVALID_REQUEST", "message": "Provide a JSON string field named text."},
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return a simple health response for local and deployed checks."""
    return {"status": "ok", "environment": ApplicationConfig.get_environment()}
