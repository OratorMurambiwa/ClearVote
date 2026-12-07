"""Mock-transport tests for Google Fact Check searches."""

import json
import os
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

from backend.app.services.FactCheckError import FactCheckError
from backend.app.services.GoogleFactCheckClient import API_KEY_ENV, GoogleFactCheckClient


class TestGoogleFactCheckClient(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {API_KEY_ENV: "unit-test-key"})
        environment.start()
        self.addCleanup(environment.stop)
        self.connection = Mock()
        self.factory = Mock(return_value=self.connection)
        self.response = self.connection.getresponse.return_value
        self.response.status = 200
        self.response.read.return_value = b""
        self.client = GoogleFactCheckClient(timeout=0.5, connection_factory=self.factory)

    def fixture(self, payload):
        self.response.read.return_value = json.dumps(payload).encode()

    def test_normalizes_claim_and_review_keeps_api_key_in_header(self):
        self.fixture({"claims": [{
            "text": " Example claim. ",
            "claimDate": "2026-09-10T10:12:06.123456789Z",
            "claimReview": [{
                "publisher": {"name": "Example Publisher"}, "title": "The review",
                "textualRating": "Missing context", "reviewDate": "2026-10-12T00:00:00Z",
                "url": "https://example.org/fact-check",
            }],
        }]})
        [result] = self.client.search("  One & two? ")
        self.assertEqual(result.claim, "Example claim.")
        self.assertEqual(result.publisher, "Example Publisher")
        self.assertEqual(result.title, "The review")
        self.assertEqual(result.rating, "Missing context")
        self.assertEqual(result.claim_date, "2026-09-10")
        self.assertEqual(result.review_date, "2026-10-12")
        self.assertEqual(result.url, "https://example.org/fact-check")
        self.factory.assert_called_once_with("factchecktools.googleapis.com", timeout=0.5)
        (method, path), kwargs = self.connection.request.call_args
        self.assertEqual(method, "GET")
        self.assertEqual(parse_qs(urlsplit(path).query)["query"], ["One & two?"])
        self.assertNotIn("unit-test-key", path)
        self.assertEqual(kwargs["headers"]["X-Goog-Api-Key"], "unit-test-key")
        self.connection.close.assert_called_once()

    def test_no_reviews_is_an_empty_list(self):
        for payload in ({}, {"claims": []}, {"claims": [{"text": "Example claim"}]}):
            self.fixture(payload)
            self.assertEqual(self.client.search("Example claim"), [])

    def test_skips_unusable_rows_when_other_reviews_are_present(self):
        self.fixture({"claims": [
            None,
            {"text": "Example", "claimReview": [
                {"url": "javascript:alert(1)"},
                {"url": "https://example.org/good", "reviewDate": "unknown"},
            ]},
        ]})
        [result] = self.client.search("Example")
        self.assertIsNone(result.review_date)
        self.assertIsNone(result.publisher)
        self.assertIsNone(result.rating)

    def test_malformed_payloads_are_not_no_matches(self):
        for body in (b"{", b"[]", b'{"claims":{}}', b'{"claims":[null]}', b"x" * 512001):
            with self.subTest(body=body[:25]):
                self.response.read.return_value = body
                with self.assertRaises(FactCheckError) as raised:
                    self.client.search("Example")
                self.assertEqual(raised.exception.reason, "malformed")

    def test_status_failures_are_sanitized(self):
        for status, reason in [
            (302, "unavailable"), (401, "authentication"), (403, "authentication"),
            (429, "rate_limit"), (504, "timeout"), (502, "unavailable"),
        ]:
            with self.subTest(status=status):
                self.response.status = status
                with self.assertRaises(FactCheckError) as raised:
                    self.client.search("Private example")
                self.assertEqual(raised.exception.reason, reason)
                self.assertNotIn("Private example", str(raised.exception))
                self.assertNotIn("unit-test-key", str(raised.exception))
    def test_google_error_reasons_classify_ambiguous_http_statuses(self):
        for status, field, reported, reason in [
            (400, "details", "API_KEY_INVALID", "authentication"),
            (403, "errors", "rateLimitExceeded", "rate_limit"),
        ]:
            self.response.status = status
            self.fixture({"error": {field: [{"reason": reported, "message": "private details"}]}})
            with self.assertRaises(FactCheckError) as raised:
                self.client.search("Example")
            self.assertEqual(raised.exception.reason, reason)
            self.assertNotIn("private details", str(raised.exception))

    def test_transport_timeout_closes_connection(self):
        self.connection.getresponse.side_effect = TimeoutError("private query")
        with self.assertRaises(FactCheckError) as raised:
            self.client.search("Example")
        self.assertEqual(raised.exception.reason, "timeout")
        self.assertNotIn("private query", str(raised.exception))
        self.connection.close.assert_called_once()

    def test_missing_configuration_and_invalid_input_do_not_send_requests(self):
        with patch.dict(os.environ, {API_KEY_ENV: ""}):
            with self.assertRaises(FactCheckError) as raised:
                self.client.search("Example")
            self.assertEqual(raised.exception.reason, "not_configured")
        for claim in (None, "  ", "x" * 501):
            with self.assertRaises(ValueError):
                self.client.search(claim)
        self.factory.assert_not_called()
