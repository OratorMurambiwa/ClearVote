"""Search Google Fact Check Tools with a server-only API credential."""

import json
import math
import os
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlencode

from backend.app.models.FactCheckReview import FactCheckReview
from backend.app.services.FactCheckError import FactCheckError
from backend.app.services.GoogleFactCheckResponse import normalize_search

API_HOST = "factchecktools.googleapis.com"
SEARCH_PATH = "/v1alpha1/claims:search"
API_KEY_ENV = "CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY"
MAX_CLAIM_LENGTH = 500
MAX_RESPONSE_BYTES = 512_000
DEFAULT_TIMEOUT_SECONDS = 5.0


class GoogleFactCheckClient:
    """Return matching publisher reviews without inferring a verdict."""

    def __init__(self, timeout: float = DEFAULT_TIMEOUT_SECONDS, connection_factory=HTTPSConnection):
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("Fact check timeout must be positive and finite.")
        self._timeout = timeout
        self._connection_factory = connection_factory

    def search(self, claim: str) -> list[FactCheckReview]:
        """Look up one bounded factual claim and return the first page of reviews."""
        if not isinstance(claim, str):
            raise ValueError("Provide a factual claim as text.")
        query = " ".join(claim.split())
        if not query or len(query) > MAX_CLAIM_LENGTH:
            raise ValueError(f"Provide a claim between 1 and {MAX_CLAIM_LENGTH} characters.")
        key = os.getenv(API_KEY_ENV, "").strip()
        if not key:
            raise FactCheckError("not_configured", "Google Fact Check is not configured.")

        path = SEARCH_PATH + "?" + urlencode({"query": query, "pageSize": 10})
        try:
            connection = self._connection_factory(API_HOST, timeout=self._timeout)
            try:
                connection.request("GET", path, headers={
                    "Accept": "application/json",
                    "X-Goog-Api-Key": key,
                })
                response = connection.getresponse()
                error_body = response.read(16_384) if response.status in (400, 403) else b""
                self._check_status(response.status, error_body)
                body = response.read(MAX_RESPONSE_BYTES + 1)
            finally:
                connection.close()
        except TimeoutError:
            raise FactCheckError("timeout", "Google Fact Check timed out.") from None
        except (HTTPException, OSError, ValueError):
            raise FactCheckError("unavailable", "Google Fact Check could not be reached.") from None

        if len(body) > MAX_RESPONSE_BYTES:
            raise FactCheckError("malformed", "Google Fact Check returned an oversized response.")
        try:
            payload = json.loads(body)
        except (ValueError, RecursionError):
            raise FactCheckError("malformed", "Google Fact Check returned invalid JSON.") from None
        return normalize_search(payload)

    @staticmethod
    def _check_status(status: int, error_body: bytes) -> None:
        reasons = GoogleFactCheckClient._provider_reasons(error_body)
        if status == 429 or reasons & {"rateLimitExceeded", "userRateLimitExceeded", "RATE_LIMIT_EXCEEDED"}:
            raise FactCheckError("rate_limit", "Google Fact Check rate limit was reached.")
        if "API_KEY_INVALID" in reasons:
            raise FactCheckError("authentication", "Google Fact Check rejected the API credential.")
        if status in (401, 403):
            raise FactCheckError("authentication", "Google Fact Check rejected the API credential.")
        if status in (408, 504):
            raise FactCheckError("timeout", "Google Fact Check timed out.")
        if status != 200:
            raise FactCheckError("unavailable", "Google Fact Check is temporarily unavailable.")

    @staticmethod
    def _provider_reasons(body: bytes) -> set[str]:
        if not body:
            return set()
        try:
            payload = json.loads(body)
        except (ValueError, RecursionError):
            return set()
        error = payload.get("error") if isinstance(payload, dict) else None
        if not isinstance(error, dict):
            return set()
        reasons = set()
        for field in ("details", "errors"):
            entries = error.get(field)
            if isinstance(entries, list):
                reasons.update(
                    item["reason"] for item in entries
                    if isinstance(item, dict) and isinstance(item.get("reason"), str)
                )
        return reasons
