import time
import unittest
from unittest.mock import Mock

from backend.app.models.FactCheckReview import FactCheckReview
from backend.app.services.EvidenceRouter import EvidenceRouter
from backend.app.services.FactCheckError import FactCheckError
from backend.app.services.LiveEvidenceProvider import LiveSearchResult


class TestEvidenceRouter(unittest.TestCase):
    def test_exact_match_skips_fallback(self):
        google, live = Mock(), Mock()
        claim = "Council approved the budget."
        google.return_value.search.return_value = [FactCheckReview(claim, "https://news.example", publisher="Review")]
        result = EvidenceRouter(google=google, live=live).retrieve(claim, time.monotonic() + 5)
        self.assertEqual(result.sources[0].match, "exact")
        live.search.assert_not_called()

    def test_related_match_survives_timeout(self):
        google, live = Mock(), Mock()
        google.return_value.search.return_value = [
            FactCheckReview("Council approved the budget in 2025.", "https://news.example"),
        ]
        live.search.return_value = LiveSearchResult("timeout")
        result = EvidenceRouter(google=google, live=live).retrieve(
            "Council approved the budget in 2026.", time.monotonic() + 5,
        )
        self.assertTrue(result.available)
        self.assertEqual(result.sources[0].match, "related")
        self.assertEqual(result.providers["live_search"], "timeout")

    def test_empty_and_failures_remain_distinct(self):
        google, live = Mock(), Mock()
        for reason in ("not_configured", "rate_limit", "authentication", "timeout"):
            google.return_value.search.side_effect = FactCheckError(reason, "Fixture")
            live.search.return_value = LiveSearchResult("empty")
            router = EvidenceRouter(google=google, live=live)
            result = router.retrieve("Claim", time.monotonic() + 5)
            self.assertTrue(result.available)
            self.assertEqual(result.providers["google_fact_check"], reason)
            live.search.return_value = LiveSearchResult("unavailable")
            self.assertFalse(router.retrieve("Claim", time.monotonic() + 5).available)
