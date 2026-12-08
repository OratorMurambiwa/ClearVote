"""HTTP coverage for CORS and sanitized analysis failures."""

import asyncio
import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.config.ApplicationConfig import ApplicationConfig
from backend.app.main import create_app


class TestAnalyzeFailures(unittest.TestCase):
    """Exercise browser preflights and analysis service failures."""

    def setUp(self):
        environment = patch.dict(os.environ, {
            "CLEARVOTE_ENV": "production",
            "CLEARVOTE_ALLOWED_ORIGIN": "https://results.example, chrome-extension://example",
            "CLEARVOTE_ANALYSIS_TIMEOUT_SECONDS": "0.01",
        })
        environment.start()
        self.addCleanup(environment.stop)
        self.client = TestClient(create_app())
        self.addCleanup(self.client.close)

    def test_preflight_allowlist(self):
        for origin, expected in (
            ("https://results.example", 200),
            ("chrome-extension://example", 200),
            ("https://other.example", 400),
        ):
            with self.subTest(origin=origin):
                response = self.client.options("/analyze", headers={
                    "Origin": origin, "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "content-type",
                })
                self.assertEqual(response.status_code, expected)
                self.assertEqual(
                    response.headers.get("access-control-allow-origin"),
                    origin if expected == 200 else None,
                )

    def test_production_wildcard_is_rejected(self):
        with patch.dict(os.environ, {"CLEARVOTE_ALLOWED_ORIGIN": "*"}):
            with self.assertRaises(ValueError):
                ApplicationConfig.get_allowed_origins()

    def test_timeout_has_cors_and_structured_body(self):
        async def slow_analysis(text):
            await asyncio.sleep(30)

        with patch("backend.app.routes.AnalyzeRoute.analysis_service.analyze", slow_analysis):
            response = self.client.post(
                "/analyze", json={"text": "Example."}, headers={"Origin": "https://results.example"}
            )
        self.assertEqual(response.status_code, 504)
        self.assertEqual(response.json()["error"], "SERVICE_UNAVAILABLE")
        self.assertEqual(response.headers["access-control-allow-origin"], "https://results.example")

    def test_failure_does_not_echo_exception(self):
        with patch(
            "backend.app.routes.AnalyzeRoute.analysis_service.analyze",
            side_effect=RuntimeError("private upstream details"),
        ):
            response = self.client.post("/analyze", json={"text": "Example."})
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["error"], "ANALYSIS_FAILED")
        self.assertNotIn("private", response.text)
