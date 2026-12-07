import unittest

from ai.benchmarks.runtime import measure_requests


class TestRuntimeBenchmark(unittest.TestCase):
    def test_records_same_fixed_workload_at_both_concurrency_levels(self):
        for workers in (1, 2):
            result = measure_requests(lambda payload: payload, [["a"], ["b"], ["c"]], workers)
            self.assertEqual(result["concurrent_workers"], workers)
            self.assertEqual(result["requests"], 3)
            self.assertEqual(len(result["service_ms"]), 3)
            self.assertGreater(result["throughput_requests_per_second"], 0)
            self.assertGreaterEqual(result["p95_service_ms"], result["median_service_ms"])
