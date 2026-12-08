import os
import unittest
from threading import Event
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.models.FactCheckReview import FactCheckReview
from backend.app.routes.AnalyzeRoute import analysis_service


class TestProductionAnalyze(unittest.TestCase):
    CLAIM = "The council approved the 2026 budget."

    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_production_never_returns_mock_and_reports_missing_provider(self):
        env = {"CLEARVOTE_ENV": "production", "CLEARVOTE_ENABLE_MOCK_ANALYSIS": "1",
               "CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY": ""}
        with patch.dict(os.environ, env):
            result = self.client.post("/analyze", json={"text": self.CLAIM})
            health = self.client.get("/ready").json()
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["status"], "VERIFICATION_UNAVAILABLE")
        self.assertEqual(health["analysis_mode"], "evidence")

    def test_fixture_provider_runs_through_actual_pipeline(self):
        with patch.object(analysis_service.pipeline.router, "google") as provider:
            provider.return_value.search.return_value = [
                FactCheckReview(self.CLAIM, "https://review.example", publisher="Review", rating="Accurate"),
            ]
            with patch.dict(os.environ, {"CLEARVOTE_ENABLE_MOCK_ANALYSIS": "0"}):
                result = self.client.post("/analyze", json={"text": self.CLAIM})
        self.assertEqual(result.json()["status"], "RELEVANT_FACT_CHECK")
        self.assertIn("original rating", result.json()["sources"][0]["snippet"])

    def test_timed_out_job_still_holds_slot_until_worker_exits(self):
        release, started = Event(), Event()

        def slow(*_):
            started.set()
            release.wait(2)
            return {}

        try:
            with self.client, patch.object(analysis_service.pipeline, "analyze", slow), patch.dict(os.environ, {
                "CLEARVOTE_ANALYSIS_TIMEOUT_SECONDS": "0.1", "CLEARVOTE_ENABLE_MOCK_ANALYSIS": "0",
            }):
                response = self.client.post("/analyze", json={"text": self.CLAIM})
                self.assertTrue(started.is_set())
                self.assertEqual(response.status_code, 504)
                self.assertEqual(self.client.get("/health").status_code, 200)
                try:
                    self.assertEqual(self.client.post("/analyze", json={"text": self.CLAIM}).status_code, 503)
                finally:
                    release.set()
        finally:
            release.set()
            self.assertTrue(analysis_service.slot.acquire(timeout=2))
            analysis_service.slot.release()
