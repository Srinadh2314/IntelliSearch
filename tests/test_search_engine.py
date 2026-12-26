import json
import unittest
from pathlib import Path

from search_engine import get_suggestions


class SearchEngineTests(unittest.TestCase):
    def test_empty_query(self):
        self.assertEqual(get_suggestions("   ", {"apple": 10}), [])

    def test_normalization_and_correction(self):
        result = get_suggestions("  PYTHN  ", {"python": 90})
        self.assertEqual(result[0], {"word": "python", "distance": 1, "frequency": 90})

    def test_distance_then_frequency_ranking(self):
        result = get_suggestions("cat", {"bat": 10, "cat": 1, "hat": 50, "dog": 99}, 1)
        self.assertEqual([item["word"] for item in result], ["cat", "hat", "bat"])

    def test_limit_and_distance_threshold(self):
        result = get_suggestions("cat", {"bat": 10, "hat": 50, "dog": 99}, 1, 1)
        self.assertEqual([item["word"] for item in result], ["hat"])
        self.assertEqual(get_suggestions("cat", {"elephant": 10}, 2), [])

    def test_dictionary_format(self):
        path = Path(__file__).resolve().parents[1] / "dictionary.json"
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        self.assertTrue(data)
        for category, words in data.items():
            with self.subTest(category=category):
                self.assertTrue(words)
                for word, frequency in words.items():
                    self.assertTrue(word.strip())
                    self.assertIsInstance(frequency, int)
                    self.assertGreater(frequency, 0)


if __name__ == "__main__":
    unittest.main()
