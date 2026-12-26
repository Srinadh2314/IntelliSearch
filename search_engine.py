
from algorithm import levenshtein_optimized


def get_suggestions(query, dictionary, max_distance=2, top_n=5):
    """
    Find and rank the closest matching words.

    Ranking:
    1. Lowest edit distance first.
    2. Highest word frequency first.
    """

    query = query.lower().strip()
    suggestions = []

    if not query:
        return suggestions

    for word, frequency in dictionary.items():
        word = word.lower()

        # Filter candidates based on word length
        if abs(len(query) - len(word)) > max_distance:
            continue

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

    return suggestions[:top_n]
