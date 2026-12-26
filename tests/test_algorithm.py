import itertools
import unittest

from algorithm import levenshtein_naive, levenshtein_optimized


class LevenshteinTests(unittest.TestCase):
    def test_known_distances(self):
        cases = [
            ("", "", 0),
            ("", "cat", 3),
            ("cat", "", 3),
            ("apple", "apple", 0),
            ("cat", "cats", 1),
            ("cat", "cut", 1),
            ("cats", "cat", 1),
            ("kitten", "sitting", 3),
            ("ab", "ba", 2),
            ("café", "cafe", 1),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                self.assertEqual(levenshtein_naive(first, second), expected)
                self.assertEqual(levenshtein_optimized(first, second), expected)

    def test_implementations_agree_on_small_strings(self):
        words = [
            "".join(chars)
            for length in range(4)
            for chars in itertools.product("ab", repeat=length)
        ]
        for first, second in itertools.product(words, repeat=2):
            with self.subTest(first=first, second=second):
                distance = levenshtein_naive(first, second)
                self.assertEqual(distance, levenshtein_optimized(first, second))
                self.assertEqual(distance, levenshtein_naive(second, first))


if __name__ == "__main__":
    unittest.main()
