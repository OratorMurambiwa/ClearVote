import unittest
from datetime import date

from ai.benchmarks.evidence_quality import report_quality


class TestEvidenceQuality(unittest.TestCase):
    def setUp(self):
        self.current = date(2026, 12, 6)
        self.run = {"provider": "fixture", "queries": [
            {"id": "text-03", "error": None, "hits": [{"url": "https://example.org/a"}]},
            {"id": "text-04", "error": None, "hits": []},
            {"id": "text-05", "error": "http_429", "hits": []},
        ]}

    def test_separates_empty_failure_and_unreviewed_quality(self):
        result = report_quality(self.run, {}, self.current)
        self.assertEqual(result["failed_or_unavailable"], 1)
        self.assertEqual(result["successful_empty"], 1)
        self.assertEqual(result["results"], 1)
        self.assertIsNone(result["direct_precision_on_judged"])

    def test_reports_independently_verified_relevance_and_publication_age(self):
        result = report_quality(self.run, {
            ("fixture", "text-03", "https://example.org/a"): {
                "label": "direct", "published_date": "2026-12-01",
            },
        }, self.current)
        self.assertEqual(result["queries_with_direct_evidence"], 1)
        self.assertEqual(result["direct_precision_on_judged"], 1.0)
        self.assertEqual(result["median_publication_age_days"], 5)

    def test_requires_all_queries(self):
        with self.assertRaises(ValueError):
            report_quality({"provider": "fixture", "queries": []}, {}, self.current)
