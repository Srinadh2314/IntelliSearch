
from algorithm import levenshtein_optimized


def get_suggestions(query, dictionary, max_distance=2, top_n=5):
    """
    Find and rank the closest matching words.

    Ranking:
    1. Lowest edit distance first.
    2. Highest word frequency first.
    """

    return search_with_stats(query, dictionary, max_distance, top_n, filter_lengths=True)["suggestions"]


def search_with_stats(query, dictionary, max_distance=2, top_n=5, *, filter_lengths):
    """Search with optional length filtering and count distance calculations."""
    query = query.lower().strip()
    suggestions = []
    checked = 0
    skipped = 0

    if not query:
        return {"suggestions": suggestions, "checked": checked, "skipped": skipped}

    for word, frequency in dictionary.items():
        word = word.lower()

        # Filter candidates based on word length
        if filter_lengths and abs(len(query) - len(word)) > max_distance:
            skipped += 1
            continue

        checked += 1
        distance = levenshtein_optimized(query, word)

        if distance <= max_distance:
            suggestions.append({
                "word": word,
                "distance": distance,
                "frequency": frequency
            })

    # Rank by distance, then frequency
    suggestions.sort(
        key=lambda item: (item["distance"], -item["frequency"])
    )

    return {"suggestions": suggestions[:top_n], "checked": checked, "skipped": skipped}
