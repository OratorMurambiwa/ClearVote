import unittest

from ai.benchmarks.check_worthy import check_worthy_id, lexical, predictor
from ai.benchmarks.classifier import measure


class TestCheckWorthyBenchmark(unittest.TestCase):
    def test_positive_label_must_be_explicit(self):
        self.assertEqual(check_worthy_id({0: "Non-factual", 1: "Check-worthy Factual"}), 1)
        with self.assertRaises(ValueError):
            check_worthy_id({0: "LABEL_0", 1: "LABEL_1"})

    def test_lexical_control_separates_assertion_and_speculation(self):
        self.assertTrue(lexical("The fictional council approved the 2024 budget."))
        self.assertFalse(lexical("The council will probably approve the 2024 budget."))
        self.assertFalse(lexical("Was the 2024 budget approved?"))

    def test_measures_the_complete_development_set(self):
        result = measure("check_worthy", *predictor("lexical"))
        self.assertEqual(result["quality"]["examples"], 20)
        self.assertIn("false_positives", result["quality"]["labels"]["true"])
