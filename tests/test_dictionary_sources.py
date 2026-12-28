import unittest

from dictionary_sources import ENGLISH_CATEGORY, merge_dictionaries


class DictionarySourceTests(unittest.TestCase):
    def test_sources_are_preserved_and_scores_use_one_scale(self):
        scores, sources = merge_dictionaries(
            {"General": {"Apple": 900}, "Technology": {"apple": 300, "widgetry": 800}},
            {"apple": 5.2, "banana": 4.8},
        )
        self.assertEqual(scores["apple"], 5.2)
        self.assertEqual(scores["widgetry"], 0)
        self.assertEqual(sources["apple"], [ENGLISH_CATEGORY, "General", "Technology"])
        self.assertEqual(sources["widgetry"], ["Technology"])
        self.assertEqual(sources["banana"], [ENGLISH_CATEGORY])

    def test_works_without_wordfreq(self):
        scores, sources = merge_dictionaries({"General": {"apple": 900}})
        self.assertEqual(scores, {"apple": 0})
        self.assertEqual(sources, {"apple": ["General"]})


if __name__ == "__main__":
    unittest.main()
