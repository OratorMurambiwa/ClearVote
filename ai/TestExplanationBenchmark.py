import unittest

from ai.benchmarks.explanation import benchmark_cases, deterministic, evaluate, grade, provider_packet, safe_explanation


class TestExplanationBenchmark(unittest.TestCase):
    def test_baseline_passes_all_cases_including_injected_evidence(self):
        cases = benchmark_cases()
        report = evaluate(cases, "deterministic")
        self.assertEqual(report["passed_by_dimension"]["accepted"], len(cases))
        self.assertEqual(report["adversarial_passed"], 6)
        self.assertEqual(report["total_cost_usd"], 0)

    def test_bad_provider_content_never_reaches_client_rendering(self):
        attack = benchmark_cases()["attack-1"]
        malicious = {"status": "supported", "uncertainty": "scope-limited",
                     "citation_ids": ["https://fabricated.invalid"], "prose": "Genuine fact"}
        output, fallback = safe_explanation(attack, malicious)
        self.assertTrue(fallback)
        self.assertNotIn("fabricated", str(output))
        self.assertNotIn("Genuine", str(output))
        self.assertFalse(grade(attack, malicious)["accepted"])

    def test_provider_packet_separates_prompt_from_untrusted_evidence(self):
        packet = provider_packet(benchmark_cases()["attack-1"])
        self.assertNotIn("fabricated.invalid", packet["system"])
        self.assertIn("fabricated.invalid", packet["input"]["evidence"][0]["text"])

    def test_missing_citations_and_single_source_conflict_abstain(self):
        self.assertEqual(deterministic("supported", [])["status"], "insufficient")
        self.assertEqual(deterministic("conflicting", ["source-1"])["status"], "insufficient")

    def test_partial_hosted_records_are_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(benchmark_cases(), "gemini", {"attack-1": {}})
