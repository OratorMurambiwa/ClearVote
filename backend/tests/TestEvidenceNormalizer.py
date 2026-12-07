import unittest

from backend.app.models.FactCheckReview import FactCheckReview
from backend.app.services.EvidenceNormalizer import fact_check, live_source, rank_sources


class TestEvidenceNormalizer(unittest.TestCase):
    def test_negation_date_and_relative_time_never_match_exactly(self):
        for claim, reviewed in [
            ("The council approved the 2025 budget.", "The council approved the 2026 budget."),
            ("The council did not approve the budget.", "The council did approve the budget."),
            ("The council approved the budget yesterday.", "The council approved the budget yesterday."),
        ]:
            self.assertEqual(fact_check(claim, FactCheckReview(reviewed, "https://example.org")).match, "related")

    def test_invalid_links_and_dates(self):
        for url in ("javascript:alert(1)", "https://user:pass@example.org", "https://example.org:bad"):
            self.assertIsNone(live_source("Budget", {"url": url, "title": "Budget"}))
        source = live_source("Budget", {"url": "https://example.org", "title": "Budget", "published_date": "invalid"})
        self.assertIsNone(source.published_date)

    def test_tracking_duplicates_keep_attribution(self):
        claim = "Council approved the budget"
        fact = fact_check(claim, FactCheckReview(claim, "https://example.org/a", publisher="Example", rating="False"))
        live = live_source(claim, {"url": "https://example.org/a?utm_medium=search", "title": claim})
        [source] = rank_sources([live, fact])
        self.assertEqual(source.rating, "False")
        self.assertEqual(source.provenance, ("google_fact_check", "live_search"))
