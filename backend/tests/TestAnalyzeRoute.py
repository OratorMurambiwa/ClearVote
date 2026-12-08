"""Exercise the API contract over HTTP."""

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.main import app


class TestAnalyzeRoute(unittest.TestCase):
    """Verify the public health, mock analysis, and validation responses."""

    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertIn("environment", response.json())

    def test_mock_response(self):
        with patch.dict("os.environ", {"CLEARVOTE_ENABLE_MOCK_ANALYSIS": "1", "CLEARVOTE_ENV": "development"}):
            response = self.client.post("/analyze", json={"text": "  Example   claim. "})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "claim": "Example claim.",
            "status": "NOT_ENOUGH_EVIDENCE",
            "assessment": "Mock result for development.",
            "explanation": "ClearVote has not verified this passage or retrieved any evidence.",
            "sources": [],
        })

    def test_invalid_request(self):
        for body in ({}, {"text": 123}, {"text": "  "}, {"text": None}):
            with self.subTest(body=body):
                response = self.client.post("/analyze", json=body)
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json()["error"], "INVALID_REQUEST")

    def test_malformed_json(self):
        response = self.client.post(
            "/analyze", content="{private", headers={"Content-Type": "application/json"}
        )
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("private", response.text)

    def test_text_too_long(self):
        response = self.client.post("/analyze", json={"text": "a" * 5001})
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json()["error"], "TEXT_TOO_LONG")
