"""
Boyer-Moore string matching (good suffix rule).

Python port of src/BoyerMooreGoodSuffix.c.
"""
from array2dot import array_gen_one_image

img_count = 0


def preprocess_longest_bp(shift_table: list[int],
                          longest_bp: list[int],
                          pattern: str,
                          m: int) -> None:
    """
    Only use longestBP[0 .. m-1].

    longestBP stands for the longest border position.
    """
    i = m - 1
    j = m

    # longestBP[m-1] = m;
    longest_bp[i] = j

    while i > 0:
        assert j > i
        """
            We already know longestBP[i] == j.
            Based on this, we want to calculate longestBP[i-1].
        """
        if pattern[i - 1] == pattern[j - 1]:
            # pattern[j-1 .. m-1] is the longest border of pattern[i-1 .. m-1]
            longest_bp[i - 1] = j - 1
            #
            i -= 1
            j -= 1
        else:
            # Case 1 found
            if shift_table[j] == 0:
                """
                    When a mismatch occurs at index (j-1),
                    shiftTable[j] will be used to skip characters in the Boyer-Moore algorithm.
                """
                shift_table[j] = j - i
            #
            if j != m:
                """
                    Try the second longest border
                """
                j = longest_bp[j]
            else:
                # no shorter border than the empty string ""
                longest_bp[i - 1] = m
                i -= 1


def preprocess_case2_and_case3(shift_table: list[int],
                               longest_bp: list[int],
                               pattern: str,
                               m: int) -> None:
    j = longest_bp[0]

    for k in range(m + 1):
        if shift_table[k] == 0:
            shift_table[k] = j
        if k < m and k == j:
            # If we comment the following line, it will lead to unnecessary comparisons.
            j = longest_bp[j]


def _gen_image(shift_table: list[int], longest_bp: list[int],
               pattern: str, m: int, text: str, n: int, j: int, i: int) -> None:
    global img_count
    array_gen_one_image("BoyerMooreGoodSuffix", "images/BoyerMooreGoodSuffix", img_count,
                        shift_table, longest_bp, pattern, m, text, n,
                        j, i)
    img_count += 1


def boyer_moore_good_suffix(pattern: str, text: str) -> None:
    i = 0
    m = len(pattern)
    n = len(text)

    assert m > 0 and n > 0
    """
        A border is a substring that is both a proper prefix and a proper suffix.

        longestBP[i]

            contains the index of the longest border of pattern[i .. m-1].
    """
    longest_bp = [0] * (m + 1)
    """
        shiftTable[i]

            contains the distance pattern will shift if mismatch occur at position i-1
    """
    shift_table = [0] * (m + 1)
    # In the C code, j == m + 1 after its initialization loop; it is shown in the first image.
    j = m + 1

    preprocess_longest_bp(shift_table, longest_bp, pattern, m)

    _gen_image(shift_table, longest_bp, pattern, m, text, n, j, i)

    preprocess_case2_and_case3(shift_table, longest_bp, pattern, m)

    while i <= n - m:
        j = m - 1

        _gen_image(shift_table, longest_bp, pattern, m, text, n, j, i)

        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1
            _gen_image(shift_table, longest_bp, pattern, m, text, n, j, i)

        if j < 0:
            print(f"{pattern} found at index {i} in {text}")
            i += shift_table[0]
        else:
            i += shift_table[j + 1]
