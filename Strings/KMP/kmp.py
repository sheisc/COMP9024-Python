"""
KMP (Knuth-Morris-Pratt) string matching.

Python port of src/KMP.c.
"""
from array2dot import array_gen_one_image

img_count = 0


def init_lpps_array(pattern: str, lpps_arr: list[int], m: int) -> None:
    """
    LPPS: the Longest Proper Prefix (also a Suffix).

    lppsArr[i] is the length of the longest proper prefix of pattern[0..i]
    which is also a suffix of pattern[0..i].
    """
    """
        Base case:

            The empty string "" (with a length of 0) is the LPPS of pattern[0 .. 0].
    """
    lpps_arr[0] = 0

    i = 1
    length = 0
    while i < m:
        """
            We have
                lppsArr[i-1] == len

            pattern[0 .. len-1] == pattern[i-len .. i-1]
        """
        if pattern[length] == pattern[i]:
            """
                pattern[0 .. len] == pattern[i-len .. i]
            """
            lpps_arr[i] = length + 1
            length += 1
            i += 1
        else:
            if length > 0:
                """
                    Since lppsArr[i-1] == len,
                    pattern[0 .. len-1] is the LPPS of pattern[0 .. i-1].

                    Try a shorter proper prefix of pattern[0 .. i-1].
                """
                length = lpps_arr[length - 1]
            else:
                # no shorter one, only "" left.
                assert length == 0
                lpps_arr[i] = 0
                i += 1


def is_lpps(pattern: str, i: int, j: int) -> bool:
    """
    Test whether pattern[0..j] is a LPPS of pattern[0..i].

    LPPS: the Longest Proper Prefix (also a Suffix)
    """
    assert i > j
    k = j
    while k >= 0:
        if pattern[i] != pattern[k]:
            return False
        k -= 1
        i -= 1
    return True


def init_lpps_array_v2(pattern: str, lpps_arr: list[int], m: int) -> None:
    """
    Naive method in calculating the length of the longest proper prefix (also a suffix).
    """
    lpps_arr[0] = 0

    for i in range(1, m):
        lpps_arr[i] = 0
        # Test each possible prefix:
        for j in range(i - 1, -1, -1):
            if is_lpps(pattern, i, j):
                # j+1 is the length of patter[0..j]
                lpps_arr[i] = j + 1
                break


def _gen_image(lpps_arr: list[int], pattern: str, m: int, text: str, n: int,
               j: int, i: int) -> None:
    global img_count
    array_gen_one_image("KMP", "images/KMP", img_count,
                        lpps_arr, pattern, m, text, n,
                        j, i)
    img_count += 1


def kmp_search(pattern: str, text: str) -> None:
    """
    Search the pattern in the text.
    """
    m = len(pattern)
    n = len(text)
    assert m > 0 and n > 0

    lpps_arr = [0] * m

    init_lpps_array(pattern, lpps_arr, m)

    i = 0
    j = 0

    while i < n:
        _gen_image(lpps_arr, pattern, m, text, n, j, i)

        if pattern[j] == text[i]:
            i += 1
            j += 1
            if j == m:
                _gen_image(lpps_arr, pattern, m, text, n, j, i)

                print(f"{pattern} found in {text} at index {i - m}")
                j = lpps_arr[m - 1]
        else:
            if j > 0:
                # try the second longest proper prefix (also a suffix)
                j = lpps_arr[j - 1]
            else:
                assert j == 0
                i += 1
