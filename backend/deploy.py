"""Container entry point and bounded production request handling."""

import asyncio
import logging
import os
import time
from collections import deque
from threading import Lock

from starlette.responses import JSONResponse

LOG = logging.getLogger("uvicorn.error")
MAX_REQUEST_BYTES = 32 * 1024


class AnalysisBudget:
    """Bound requests per process without identifying callers."""

    def __init__(self, limit, now=time.monotonic):
        if not 0 <= limit <= 300:
            raise ValueError("Analysis rate limit must be between 0 and 300.")
        self.limit = limit
        self.now = now
        self.history = deque()
        self.lock = Lock()

    def admit(self):
        if not self.limit:
            return True
        with self.lock:
            now = self.now()
            while self.history and self.history[0] <= now - 60:
                self.history.popleft()
            if len(self.history) >= self.limit:
                return False
            self.history.append(now)
            return True


class AnalysisRequestLimits:
    """Bound analysis body downloads and log only route outcomes."""

    def __init__(self, app):
        self.app = app
        self.budget = AnalysisBudget(int(os.getenv("CLEARVOTE_ANALYSIS_RATE_LIMIT", "0")))

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] != "/analyze" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return

        started = time.monotonic()
        status = 500

        async def track(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            if not self.budget.admit():
                limited = JSONResponse(
                    status_code=429, headers={"Retry-After": "60"}, content={
                        "error": "SERVICE_UNAVAILABLE", "message": "Too many analysis requests. Try again later.",
                    },
                )
                await limited(scope, receive, track)
                return
            body = await self.read_body(receive)
            if body is None:
                status = 499
                return
            if isinstance(body, JSONResponse):
                await body(scope, receive, track)
                return

            async def replay():
                nonlocal body
                if body is None:
                    return await receive()
                message = {"type": "http.request", "body": bytes(body), "more_body": False}
                body = None
                return message

            await self.app(scope, replay, track)
        finally:
            LOG.info("analysis_request status=%d duration_ms=%d", status, (time.monotonic() - started) * 1000)

    @staticmethod
    async def read_body(receive):
        data = bytearray()
        try:
            async with asyncio.timeout(5):
                while True:
                    message = await receive()
                    if message["type"] == "http.disconnect":
                        return None
                    chunk = message.get("body", b"")
                    if len(data) + len(chunk) > MAX_REQUEST_BYTES:
                        return JSONResponse(status_code=413, content={
                            "error": "TEXT_TOO_LONG", "message": "The request body exceeds the allowed size.",
                        })
                    data.extend(chunk)
                    if not message.get("more_body"):
                        return data
        except TimeoutError:
            return JSONResponse(status_code=408, content={
                "error": "INVALID_REQUEST", "message": "The request body timed out.",
            })


def main():
    import uvicorn

    os.environ["CLEARVOTE_ENV"] = "production"
    os.environ["CLEARVOTE_ENABLE_MOCK_ANALYSIS"] = "0"
    os.environ.setdefault("CLEARVOTE_ANALYSIS_RATE_LIMIT", "12")
    uvicorn.run(
        "backend.app.main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8080")),
        workers=1, limit_concurrency=16, timeout_keep_alive=5, timeout_graceful_shutdown=15,
        access_log=False, server_header=False,
    )


if __name__ == "__main__":
    main()
