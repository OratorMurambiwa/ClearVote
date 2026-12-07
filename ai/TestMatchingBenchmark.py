import unittest

from ai.benchmarks.matching import assess, lexical, model_input


class TestMatchingBenchmark(unittest.TestCase):
    def test_applies_model_specific_input_prompts(self):
        self.assertEqual(model_input("e5", "Hello", True), "query: Hello")
        self.assertEqual(model_input("e5", "Hello", False), "passage: Hello")
        self.assertIn("searching relevant passages", model_input("bge", "Hello", True))
        self.assertEqual(model_input("minilm", "Hello", True), "Hello")

    def test_ranks_evidence_and_applies_thresholds(self):
        rows = [
            {"id": "one", "claim_id": "claim", "relevant": True},
            {"id": "two", "claim_id": "claim", "relevant": False},
        ]
        report = assess(rows, {"one": 0.8, "two": 0.4})
        self.assertEqual(report["ranking"][0]["precision_at_k"], 1.0)
        self.assertEqual(report["thresholds"][0]["labels"]["true"]["false_positives"], 1)
        self.assertEqual(report["thresholds"][1]["labels"]["true"]["f1"], 1.0)

    def test_lexical_control_is_symmetric_and_bounded(self):
        self.assertEqual(lexical("vote count", "Count today"), 1 / 3)
        self.assertEqual(lexical("", ""), 0.0)
