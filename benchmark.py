
import time
import tracemalloc
from itertools import islice
from statistics import median

from algorithm import levenshtein_naive, levenshtein_optimized
from search_engine import search_with_stats


def benchmark_search(dictionary, queries, max_distance=2, repeats=3):
    """Compare identical searches with and without the length filter.

    Both paths use the same two-row distance algorithm and ranking. Timing
    covers a complete pass over all queries, excluding dictionary loading.
    """
    if not queries or repeats < 1:
        raise ValueError("Provide queries and at least one repeat.")
    results = {}
    for filtered, label in [(False, "exhaustive"), (True, "filtered")]:
        times = []
        for _ in range(repeats):
            start = time.perf_counter()
            searches = [
                search_with_stats(query, dictionary, max_distance, 5, filter_lengths=filtered)
                for query in queries
            ]
            times.append(time.perf_counter() - start)
        results[label] = {
            "seconds": median(times),
            "checked": sum(item["checked"] for item in searches),
            "skipped": sum(item["skipped"] for item in searches),
            "suggestions": [item["suggestions"] for item in searches],
        }
    results["identical"] = results["exhaustive"]["suggestions"] == results["filtered"]["suggestions"]
    return results


def limit_dictionary(dictionary, size):
    """Take the first size entries in the dictionary's existing order."""
    return dict(islice(dictionary.items(), size))


def measure_performance(function, word1, word2):
    """Measure execution time and peak memory usage."""

    tracemalloc.start()
    start_time = time.perf_counter()

    distance = function(word1, word2)

    execution_time = time.perf_counter() - start_time
    current_memory, peak_memory = tracemalloc.get_traced_memory()

    tracemalloc.stop()

    return {
        "distance": distance,
        "execution_time": execution_time,
        "peak_memory_kb": peak_memory / 1024
    }


def run_benchmark():
    test_cases = [
        ("amazom", "amazon"),
        ("pythom", "python"),
        ("googel", "google"),
        ("computor", "computer"),
        ("developar", "developer")
    ]

    print("\nSEARCHIQ - ALGORITHM PERFORMANCE")
    print("=" * 65)

    for word1, word2 in test_cases:
        naive = measure_performance(
            levenshtein_naive, word1, word2
        )

        optimized = measure_performance(
            levenshtein_optimized, word1, word2
        )

        print(f"\nInput: {word1} | Expected: {word2}")
        print(f"Naive Distance: {naive['distance']}")
        print(f"Optimized Distance: {optimized['distance']}")
        print(
            f"Naive Time: {naive['execution_time'] * 1000:.4f} ms"
        )
        print(
            f"Optimized Time: {optimized['execution_time'] * 1000:.4f} ms"
        )
        print(
            f"Naive Peak Memory: {naive['peak_memory_kb']:.4f} KB"
        )
        print(
            f"Optimized Peak Memory: {optimized['peak_memory_kb']:.4f} KB"
        )

    print("\nBenchmark completed!")


if __name__ == "__main__":
    run_benchmark()
