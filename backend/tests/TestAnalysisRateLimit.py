import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.deploy import AnalysisBudget


class TestAnalysisRateLimit(unittest.TestCase):
    def test_old_requests_expire_without_collecting_client_identity(self):
        clock = [5.0]
        budget = AnalysisBudget(2, now=lambda: clock[0])
        self.assertTrue(budget.admit())
        self.assertTrue(budget.admit())
        self.assertFalse(budget.admit())
        clock[0] += 60
        self.assertTrue(budget.admit())

    def test_http_rate_limit_is_structured_and_leaves_health_available(self):
        with patch.dict("os.environ", {"CLEARVOTE_ANALYSIS_RATE_LIMIT": "1"}):
            with TestClient(create_app()) as client:
                self.assertEqual(client.post("/analyze", json={"text": "A cat slept."}).status_code, 200)
                rejected = client.post("/analyze", json={"text": "A cat slept."})
                self.assertEqual(rejected.status_code, 429)
                self.assertEqual(rejected.json()["error"], "SERVICE_UNAVAILABLE")
                self.assertEqual(rejected.headers["Retry-After"], "60")
                self.assertEqual(client.get("/health").status_code, 200)
