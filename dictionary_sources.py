"""Combine candidate dictionaries while retaining their sources."""

import json
from functools import lru_cache
from pathlib import Path

from english_dictionary import load_english_dictionary

AUTO_CATEGORY = "Automatic (all dictionaries)"
ENGLISH_CATEGORY = "English (Wordfreq)"


def merge_dictionaries(categories, english=None):
    """Return comparable Zipf scores and the sources for each candidate.

    Curated frequencies use a different scale, so words absent from Wordfreq
    receive a zero score and are ranked after equally close English words.
    """
    scores = {}
    sources = {}
    for word, score in (english or {}).items():
        word = word.lower()
        scores[word] = score
        sources[word] = [ENGLISH_CATEGORY]
    for category, words in categories.items():
        for word in words:
            word = word.lower()
            scores.setdefault(word, 0)
            sources.setdefault(word, []).append(category)
    return scores, sources


@lru_cache(maxsize=2)
def load_automatic_dictionary(include_english):
    with Path(__file__).with_name("dictionary.json").open(encoding="utf-8") as file:
        categories = json.load(file)
    english = load_english_dictionary() if include_english else None
    return merge_dictionaries(categories, english)
