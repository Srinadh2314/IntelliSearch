
def levenshtein_naive(word1, word2):
    """
    Calculate Levenshtein distance using a full DP matrix.
    """
    m = len(word1)
    n = len(word2)

    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i

    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if word1[i - 1] == word2[j - 1] else 1

            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost
            )

    return dp[m][n]


def levenshtein_optimized(word1, word2):
    """
    Calculate Levenshtein distance using two DP rows.
    Uses less memory than the full matrix.
    """
    if len(word1) < len(word2):
        word1, word2 = word2, word1

    previous_row = list(range(len(word2) + 1))

    for i, char1 in enumerate(word1, start=1):
        current_row = [i]

        for j, char2 in enumerate(word2, start=1):
            insertions = current_row[j - 1] + 1
            deletions = previous_row[j] + 1
            substitutions = previous_row[j - 1] + (char1 != char2)

            current_row.append(
                min(insertions, deletions, substitutions)
            )

        previous_row = current_row

    return previous_row[-1]
