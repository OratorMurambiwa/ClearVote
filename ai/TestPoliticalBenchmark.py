import unittest

from ai.benchmarks.classifier import measure
from ai.benchmarks.political import entailment_id, lexical, predictor


class TestPoliticalBenchmark(unittest.TestCase):
    def test_keyword_control_does_not_use_gold_labels(self):
        self.assertTrue(lexical("The council voted."))
        self.assertFalse(lexical("Bake the bread."))

    def test_entailment_is_resolved_from_labels(self):
        self.assertEqual(entailment_id({0: "NEUTRAL", 1: "ENTAILMENT"}), 1)
        with self.assertRaises(ValueError):
            entailment_id({1: "LABEL_1"})

    def test_measures_every_passage_and_preserves_false_positives(self):
        report = measure("political", *predictor("lexical"))
        self.assertEqual(len(report["cases"]), 20)
        self.assertGreater(report["quality"]["labels"]["true"]["false_positives"], 0)
        self.assertGreaterEqual(report["median_latency_ms"], 0)
