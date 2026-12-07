import unittest
from unittest.mock import patch

from ai.benchmarks.retrieval import NoRedirects, measure, normalize


class TestRetrievalBenchmark(unittest.TestCase):
    def test_normalize_keeps_distinct_safe_links_in_order(self):
        records = {"articles": [
            {"url": "javascript:alert(1)"},
            {"url": "https://example.org/a", "title": "A", "seendate": "20261206T010000Z"},
            {"url": "https://example.org/a", "title": "duplicate"},
            {"url": "https://example.org/b"},
        ]}
        hits = normalize(records, "articles", "seendate")
        self.assertEqual([hit["title"] for hit in hits], ["A", None])
        self.assertEqual(hits[0]["date"], "20261206T010000Z")

    def test_distinguishes_no_results_from_missing_credentials(self):
        with patch("ai.benchmarks.retrieval.tavily", side_effect=[[], LookupError()]):
            report = measure("tavily", ("text-03", "text-04"))
        self.assertEqual(report["successful_queries"], 1)
        self.assertEqual(report["queries_with_results"], 0)
        self.assertIsNone(report["queries"][0]["error"])
        self.assertEqual(report["queries"][1]["error"], "missing_credentials")

    def test_redirects_do_not_forward_provider_requests(self):
        self.assertIsNone(NoRedirects().redirect_request(
            None, None, 302, "moved", {}, "https://other.example/",
        ))
