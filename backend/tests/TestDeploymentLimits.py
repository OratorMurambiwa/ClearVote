import unittest

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.deploy import MAX_REQUEST_BYTES


class TestDeploymentLimits(unittest.TestCase):
    def test_oversized_stream_is_rejected_without_logging_content(self):
        with TestClient(app) as client, self.assertLogs("uvicorn.error", level="INFO") as logs:
            response = client.post("/analyze", content=iter([b"secret-" * 4000, b"x" * MAX_REQUEST_BYTES]))
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json()["error"], "TEXT_TOO_LONG")
        self.assertNotIn("secret", " ".join(logs.output))

    def test_normal_request_and_readiness(self):
        with TestClient(app) as client:
            response = client.post("/analyze", json={"text": "A cat slept on the sofa."})
            health = client.get("/health")
            ready = client.get("/ready")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(health.json()["status"], "ok")
        self.assertIn("analysis_mode", ready.json())
