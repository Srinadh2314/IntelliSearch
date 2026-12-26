"""Build a bounded English candidate list from Wordfreq at runtime."""

from functools import lru_cache


@lru_cache(maxsize=1)
def load_english_dictionary():
    """Return common English words mapped to their Wordfreq Zipf scores."""
    from wordfreq import top_n_list, zipf_frequency

    words = top_n_list("en", 20000)
    return {
        word: zipf_frequency(word, "en")
        for word in words
        if word.isascii() and word.isalpha() and 2 <= len(word) <= 24
    }
