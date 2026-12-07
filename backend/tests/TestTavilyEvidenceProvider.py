import time
import unittest
from unittest.mock import Mock, patch

from backend.app.services.TavilyEvidenceProvider import TavilyEvidenceProvider


class TestTavilyEvidenceProvider(unittest.TestCase):
    def test_default_and_failures(self):
        connect = Mock()
        deadline = time.monotonic() + 10
        self.assertEqual(TavilyEvidenceProvider(connect=connect).search("Claim", deadline).status, "disabled")
        provider = TavilyEvidenceProvider(enabled=True, connect=connect)
        with patch.dict("os.environ", {"TAVILY_API_KEY": ""}):
            self.assertEqual(provider.search("Claim", deadline).status, "not_configured")
        connect.assert_not_called()
        with patch.dict("os.environ", {"TAVILY_API_KEY": "fixture"}):
            response = connect.return_value.getresponse.return_value
            for code, result in [(302, "malformed"), (403, "authentication"), (429, "rate_limit"),
                                 (504, "timeout"), (503, "unavailable")]:
                response.status = code
                connect.reset_mock()
                self.assertEqual(provider.search("Claim", deadline).status, result)
                self.assertEqual(connect.call_count, 2 if code == 503 else 1)
            response.status = 200
            for body, result in [(b'{"results":[]}', "empty"), (b'{"results":[{}]}', "success"),
                                 (b'{', "malformed"), (b"x" * 256001, "malformed")]:
                response.read1.side_effect = [body, b""]
                self.assertEqual(provider.search("Claim", deadline).status, result)
            self.assertEqual(provider.search("Claim", 0).status, "timeout")
