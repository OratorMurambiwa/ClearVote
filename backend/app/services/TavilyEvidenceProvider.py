"""Opt-in, provisional Tavily search adapter."""

import json
import os
import time
from http.client import HTTPException, HTTPSConnection

from backend.app.services.LiveEvidenceProvider import LiveSearchResult


class TavilyEvidenceProvider:
    """Search a fixed HTTPS endpoint using a backend-only credential."""

    MAX_BYTES = 256_000

    def __init__(self, *, enabled=False, timeout=3.0, retries=1, connect=HTTPSConnection):
        if not 0 < timeout <= 30 or not 0 <= retries <= 2:
            raise ValueError("Invalid live retrieval limits.")
        self.enabled = enabled
        self.timeout = timeout
        self.retries = retries
        self.connect = connect

    def search(self, claim: str, deadline: float) -> LiveSearchResult:
        if not self.enabled:
            return LiveSearchResult("disabled")
        key = os.getenv("TAVILY_API_KEY", "").strip()
        if not key:
            return LiveSearchResult("not_configured")
        if not claim.strip() or len(claim) > 500:
            return LiveSearchResult("malformed")
        cutoff = min(deadline, time.monotonic() + self.timeout)
        body = json.dumps({"query": claim, "search_depth": "basic", "max_results": 5,
                           "include_raw_content": False, "include_answer": False})
        for attempt in range(self.retries + 1):
            remaining = cutoff - time.monotonic()
            if remaining <= 0:
                return LiveSearchResult("timeout")
            status = self._request(body, key, cutoff, remaining)
            if status.status != "unavailable" or attempt == self.retries:
                return status
        raise AssertionError("Unreachable retry state")

    def _request(self, body, key, cutoff, remaining):
        connection = self.connect("api.tavily.com", timeout=remaining)
        try:
            connection.request("POST", "/search", body, {
                "Authorization": "Bearer " + key, "Content-Type": "application/json",
            })
            response = connection.getresponse()
            if response.status == 429:
                return LiveSearchResult("rate_limit")
            if response.status in (401, 403):
                return LiveSearchResult("authentication")
            if response.status in (408, 504):
                return LiveSearchResult("timeout")
            if response.status != 200:
                return LiveSearchResult("unavailable" if response.status >= 500 else "malformed")
            data = bytearray()
            while len(data) <= self.MAX_BYTES:
                if time.monotonic() >= cutoff:
                    return LiveSearchResult("timeout")
                chunk = response.read1(min(8192, self.MAX_BYTES + 1 - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
            if len(data) > self.MAX_BYTES:
                return LiveSearchResult("malformed")
            payload = json.loads(data)
            rows = payload.get("results") if isinstance(payload, dict) else None
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                return LiveSearchResult("malformed")
            return LiveSearchResult("success" if rows else "empty", tuple(rows[:5]))
        except TimeoutError:
            return LiveSearchResult("timeout")
        except (HTTPException, OSError):
            return LiveSearchResult("unavailable")
        except (ValueError, RecursionError):
            return LiveSearchResult("malformed")
        finally:
            connection.close()
