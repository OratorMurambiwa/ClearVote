import unittest

from ai.benchmarks.verification import decide, FIXTURES, LABELS, nli_label_ids
from ai.evaluation.score import read_rows


class TestVerificationBenchmark(unittest.TestCase):
    def test_aggregation_requires_confident_evidence_and_preserves_conflict(self):
        for rows, expected in [
            ([], "insufficient"),
            ([{"supported": .79, "refuted": .05}], "insufficient"),
            ([{"supported": .9, "refuted": .05}], "supported"),
            ([{"supported": .05, "refuted": .9}], "refuted"),
            ([{"supported": .9, "refuted": .02}, {"supported": .01, "refuted": .9}], "conflicting"),
        ]:
            self.assertEqual(decide(rows, .8), expected)

    def test_model_label_order_is_verified(self):
        self.assertEqual(nli_label_ids({0: "NEUTRAL", 1: "entailment", 2: "contradiction"}),
                         {"supported": 1, "refuted": 2, "insufficient": 0})
        with self.assertRaises(ValueError):
            nli_label_ids({0: "LABEL_0", 1: "LABEL_1"})

    def test_civic_splits_are_disjoint_and_cover_four_labels(self):
        development = read_rows(FIXTURES / "development.jsonl")
        holdout = read_rows(FIXTURES / "holdout.jsonl")
        for rows in (development, holdout):
            self.assertEqual({r["expected"] for r in rows.values()}, set(LABELS))
        self.assertFalse(development.keys() & holdout.keys())
        self.assertFalse({r["group"] for r in development.values()} & {r["group"] for r in holdout.values()})

    def test_public_holdout_retains_row_indices_and_class_coverage(self):
        rows = read_rows(FIXTURES / "snli-holdout.jsonl")
        self.assertEqual(len(rows), 12)
        for label in ("supported", "refuted", "insufficient"):
            self.assertEqual(sum(row["expected"] == label for row in rows.values()), 4)
        for key, row in rows.items():
            self.assertEqual(key, f'snli-test-{row["source_row"]}')
            self.assertEqual(len(row["evidence"]), 1)
