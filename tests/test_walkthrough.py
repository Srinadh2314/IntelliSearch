import itertools
import unittest

from algorithm import levenshtein_naive
from walkthrough import edit_walkthrough


class WalkthroughTests(unittest.TestCase):
    def test_matrix_and_edits_match_distance(self):
        words = ["".join(chars) for size in range(4) for chars in itertools.product("ab", repeat=size)]
        for source, target in itertools.product(words, repeat=2):
            with self.subTest(source=source, target=target):
                matrix, edits = edit_walkthrough(source, target)
                distance = levenshtein_naive(source, target)
                self.assertEqual(matrix[-1][-1], distance)
                self.assertEqual(len(edits), distance)


if __name__ == "__main__":
    unittest.main()
