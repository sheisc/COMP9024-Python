"""
Boyer-Moore string matching (bad character rule).

Python port of src/BoyerMooreBadChar.c.
"""
from array2dot import array_gen_one_image, NUM_OF_CHARS

img_count = 0

last_occurrences: list[int] = [-1] * NUM_OF_CHARS

"""
    A bad char is a character in the text which has caused a mismatch
    at the current position.
"""


def init_last_occurrences(pattern: str, m: int, last_occurrences: list[int]) -> None:
    for i in range(NUM_OF_CHARS):
        last_occurrences[i] = -1

    for i in range(m):
        val = ord(pattern[i])
        # save the last occurrence of a character in the pattern
        last_occurrences[val] = i


def _gen_image(pattern: str, m: int, text: str, n: int, j: int, i: int) -> None:
    global img_count
    array_gen_one_image("BoyerMooreBadChar", "images/BoyerMooreBadChar", img_count,
                        last_occurrences, pattern, m, text, n,
                        j, i)
    img_count += 1


def boyer_moore_bad_char(pattern: str, text: str) -> None:
    n = len(text)
    m = len(pattern)
    # index i for traversing the text
    i = 0

    assert m > 0 and n > 0

    init_last_occurrences(pattern, m, last_occurrences)

    while i <= (n - m):
        # index j for traversing the pattern from right to left
        j = m - 1

        _gen_image(pattern, m, text, n, j, i)

        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1
            _gen_image(pattern, m, text, n, j, i)

        if j < 0:
            # Found one
            print(f"{pattern} found at index {i} in {text}")
            if i + m < n:
                # make sure text[i+m] is a legal access, not out-of-bound.
                bad_char = text[i + m]
                val = ord(bad_char)
                shift_val = m - last_occurrences[val]
                i += shift_val
            else:
                i += 1
        else:
            bad_char = text[i + j]
            val = ord(bad_char)
            last_index = last_occurrences[val]
            if j > last_index:
                """
                (1)
                    The last occurrence of the badChar b is on the left side of pattern[j]
                    in the pattern.


                                        j
                    pattern:      . b . a . . .

                       text:  . . . . . b . . .
                                  i

                (2) lastIndex == -1

                    the badChar b does not exist in the pattern.
                """
                shift_val = j - last_index
                i += shift_val
            else:
                """
                    The last occurrence of the badChar b is NOT ot on the left side of pattern[j]
                    in the pattern.

                                        j
                    pattern:      . . . a . . b . .

                       text:  . . . . . b . . b . .
                                  i
                """
                i += 1
