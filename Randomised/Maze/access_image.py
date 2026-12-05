"""
Python port of AccessImage.c

    img[0][0], img[0][1], ..., img[0][2047],
    img[1][0], img[1][1], ..., img[1][2047],
    ...
    img[1023][0], ....         img[1023][2047]

    To get a contiguous row-major 2D array of C ints (like 'int img[ROWS][COLS]'),
    we use array.array('i') of ROWS * COLS elements and compute the index
    row * COLS + col ourselves.

    NOTE: Python is ~100x slower than C here, so each function is called
    N_REPEATS = 3 times instead of 1000 times.  The interpreter overhead hides
    much of the cache effect, so the gap between F() and G() is much smaller
    than in C (where F() is about 10x slower), but column-by-column access is
    still measurably slower.
"""
import time
from array import array

ROWS = 1024
COLS = 2048

N_REPEATS = 3

img = array('i', bytes(4 * ROWS * COLS))


def F() -> None:
    """
    Time complexity:

        O(ROWS * COLS)

    Access the image column by column.  (Much slower)

       img[0][0], img[1][0], img[2][0], ...
    """
    a = img
    for col in range(COLS):
        for row in range(ROWS):
            a[row * COLS + col] = 0


def G() -> None:
    """
    Time complexity:

        O(ROWS * COLS)

    Access the image row by row.   (Much faster)

        img[0][0], img[0][1], img[0][2],  ...
    """
    a = img
    for row in range(ROWS):
        for col in range(COLS):
            a[row * COLS + col] = 0


def get_time_in_us() -> int:
    return time.time_ns() // 1000


def Test(func, func_name: str) -> None:
    start = get_time_in_us()
    for i in range(N_REPEATS):
        func()
    end = get_time_in_us()
    print("TimeNeeded in %s = %d us" % (func_name, end - start))


#   $ python3 access_image.py
def main() -> None:
    Test(F, "F()")
    Test(G, "G()")


if __name__ == "__main__":
    main()
