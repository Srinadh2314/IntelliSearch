"""Small, inspectable Levenshtein examples for the learning tab."""


def edit_walkthrough(source, target):
    """Return the full DP matrix and one minimum-cost sequence of edits."""
    rows, cols = len(source), len(target)
    matrix = [list(range(cols + 1))]
    for i, char in enumerate(source, 1):
        row = [i]
        for j, other in enumerate(target, 1):
            row.append(min(matrix[i - 1][j] + 1, row[j - 1] + 1,
                           matrix[i - 1][j - 1] + (char != other)))
        matrix.append(row)

    edits = []
    i, j = rows, cols
    while i or j:
        if i and j and matrix[i][j] == matrix[i - 1][j - 1] + (source[i - 1] != target[j - 1]):
            if source[i - 1] != target[j - 1]:
                edits.append(f"Replace ‘{source[i - 1]}’ with ‘{target[j - 1]}’")
            i, j = i - 1, j - 1
        elif i and matrix[i][j] == matrix[i - 1][j] + 1:
            edits.append(f"Delete ‘{source[i - 1]}’")
            i -= 1
        else:
            edits.append(f"Insert ‘{target[j - 1]}’")
            j -= 1
    return matrix, list(reversed(edits))
