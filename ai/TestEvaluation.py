"""Regression tests for evaluation fixtures and scoring."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ai.evaluation.metrics import classification, ranking
from ai.evaluation.score import DATA_DIR, VERDICTS, read_rows, score


class TestEvaluation(unittest.TestCase):
    """Validate fixture integrity, input validation, and metric formulas."""

    def test_dataset_links_and_labels(self):
        passages = read_rows(DATA_DIR / "passages.jsonl")
        pairs = read_rows(DATA_DIR / "evidence.jsonl")
        for field in ("political", "check_worthy"):
            self.assertEqual({row[field] for row in passages.values()}, {True, False})
        self.assertEqual({row["verdict"] for row in pairs.values()}, set(VERDICTS))
        for row in pairs.values():
            passage = passages[row["claim_id"]]
            self.assertEqual((row["claim"], row["group"]), (passage["text"], passage["group"]))
            self.assertEqual(bool(row["source_url"]), row["origin"] == "source_backed")

    def test_classification_penalizes_false_positives(self):
        report = classification([True, False, True], [True, True, False], (True, False))
        self.assertAlmostEqual(report["accuracy"], 1 / 3)
        self.assertEqual(report["labels"]["true"]["false_positives"], 1)
        self.assertEqual(report["labels"]["true"]["recall"], 0.5)

    def test_ranking_counts_only_queries_with_relevant_items(self):
        rows = [
            {"claim_id": "a", "id": "x", "relevant": False},
            {"claim_id": "a", "id": "y", "relevant": True},
            {"claim_id": "b", "id": "z", "relevant": False},
        ]
        result = ranking(rows, {"x": 0.9, "y": 0.2, "z": 0.1}, 1)
        self.assertEqual(result["precision_at_k"], 0)
        self.assertEqual(result["recall_at_k"], 0)
        self.assertEqual(result["mean_reciprocal_rank"], 0.5)
        self.assertEqual(result["claims_without_relevant_evidence"], 1)

    def test_score_validates_complete_predictions(self):
        passages = read_rows(DATA_DIR / "passages.jsonl")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "predictions.jsonl"
            path.write_text('{"id":"unknown","prediction":true}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unknown IDs"):
                score("political", path, 1)
            path.write_text("\n".join(
                json.dumps({"id": key, "prediction": row["political"]})
                for key, row in passages.items()
            ), encoding="utf-8")
            self.assertEqual(score("political", path, 1)["accuracy"], 1.0)

    def test_duplicate_prediction_ids_are_rejected(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "predictions.jsonl"
            path.write_text('{"id":"x"}\n{"id":"x"}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unique"):
                read_rows(path)
