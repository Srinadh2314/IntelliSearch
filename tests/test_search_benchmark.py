import unittest

from benchmark import benchmark_search, limit_dictionary
from search_engine import get_suggestions, search_with_stats


class SearchBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.words = {"cat": 50, "cart": 20, "bat": 30, "elephant": 10, "a": 1}

    def test_filter_skips_only_impossible_candidates(self):
        for query in ["cat", "cart", " elephant ", "a", "", "z"]:
            for distance in range(1, 4):
                with self.subTest(query=query, distance=distance):
                    full = search_with_stats(query, self.words, distance, filter_lengths=False)
                    filtered = search_with_stats(query, self.words, distance, filter_lengths=True)
                    self.assertEqual(full["suggestions"], filtered["suggestions"])
                    self.assertEqual(filtered["suggestions"], get_suggestions(query, self.words, distance))
                    self.assertEqual(full["checked"], filtered["checked"] + filtered["skipped"])

    def test_benchmark_counts_per_batch(self):
        result = benchmark_search(self.words, ["cat", "a"], repeats=1)
        self.assertTrue(result["identical"])
        self.assertEqual(result["exhaustive"]["checked"], 10)
        self.assertLess(result["filtered"]["checked"], 10)
        self.assertEqual(list(limit_dictionary(self.words, 2)), ["cat", "cart"])

    def test_empty_queries_rejected(self):
        with self.assertRaises(ValueError):
            benchmark_search(self.words, [])


if __name__ == "__main__":
    unittest.main()
