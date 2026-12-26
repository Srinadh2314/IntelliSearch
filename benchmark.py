
import time
import tracemalloc

from algorithm import levenshtein_naive, levenshtein_optimized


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
