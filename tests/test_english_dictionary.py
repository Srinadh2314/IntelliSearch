import unittest
from unittest.mock import patch

from english_dictionary import load_english_dictionary


class EnglishDictionaryTests(unittest.TestCase):
    def tearDown(self):
        load_english_dictionary.cache_clear()

    def test_filters_and_caches_wordfreq_words(self):
        with patch("wordfreq.top_n_list", return_value=["apple", "can't", "éclair", "a", "pear"]), \
             patch("wordfreq.zipf_frequency", side_effect=lambda word, lang: {"apple": 5.1, "pear": 4.2}[word]):
            words = load_english_dictionary()
            self.assertEqual(words, {"apple": 5.1, "pear": 4.2})
            self.assertIs(words, load_english_dictionary())


if __name__ == "__main__":
    unittest.main()
