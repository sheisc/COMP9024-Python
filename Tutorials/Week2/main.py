"""Bubble Sort (Python port of COMP9024/Tutorials/Week2/src/BubbleSort.c)

Python has no pointers. A C pointer `int *ptr` into an array is emulated here by
passing the list itself (plus indices where needed).
"""
import inspect
from typing import Callable


def swap(arr: list[int], i: int, j: int) -> None:
    """
    Swap the values of arr[i] and arr[j].
    (In C: Swap(int *pa, int *pb) swaps the two integer variables pointed to by pa and pb.)
    """
    tmp = arr[i]
    arr[i] = arr[j]
    arr[j] = tmp


def swap2(a: int, b: int) -> None:
    """
    Why swap2(a, b) doesn't work?

        Only the values of the two parameters a and b (local names) are swapped.
    """
    print(f"a = {a}, b = {b}")
    tmp = a
    a = b
    b = tmp
    print(f"a = {a}, b = {b}")


def print_array(ptr: list[int], n: int) -> None:
    """
    Print the first n values of ptr:

        ptr[0],  ptr[1],    ptr[2],    ...,  ptr[n-1]
    """
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def bubble_sort(ptr: list[int], n: int) -> None:
    """
    Bubble sort the n numbers in ptr.
    The elements are sorted in ascending order (from the least to the greatest).
    """
    # 1. i_max represents the max value of i in a pass
    #       (in the following "if ptr[i] > ptr[i+1]")
    # 2. (n-1) passes needed in Bubble Sort
    for i_max in range(n - 2, -1, -1):  # (n-1) passes
        # print() is quite useful in observing the behavior of a program
        print(f"............... iMax = {i_max} ...............\n")
        print_array(ptr, i_max + 2)
        print("\n")

        # i is in [0, i_max] in the current pass
        for i in range(0, i_max + 1):
            if ptr[i] > ptr[i + 1]:
                swap(ptr, i, i + 1)

                print(f"After swapping ptr[{i}] and ptr[{i + 1}]:")
                print_array(ptr, i_max + 2)
                print()


# The C version disables the following code with "#if 0".
# Here it is kept as an unused string literal; complete Q1-Q5 and turn it into code.
# Tip: uncomment the hinted line in main() before removing the two r""" lines,
# because removing them shifts the line numbers.
r"""
def is_less(a: int, b: int) -> bool:
    return a < b


def is_larger(a: int, b: int) -> bool:
    return a > b


# A function type (C: typedef int (*ComparatorFuncPtr)(int, int);)
ComparatorFuncPtr = Callable[[int, int], bool]


def bubble_sort2(ptr: list[int], n: int, compare: ComparatorFuncPtr) -> None:
    for i_max in range(n - 2, -1, -1):
        # C: for (int i = 0; ____Q1_____; _____Q2____) { ... }
        i = 0
        while ____Q1_____:
            if _____Q3_____:
                ____Q4____
            _____Q2____


def test_bubble_sort2() -> int:
    arr = [30, 50, 20, 10, 60, 40]
    length = len(arr)

    # a variable which refers to the function is_larger()
    fptr = is_larger
    print("Before sorting:")
    print_array(arr, length)
    bubble_sort2(arr, length, fptr)
    # in ascending order
    print("After sorting:")
    print_array(arr, length)

    # a variable which refers to the function is_less()
    fptr = ____Q5____
    print("\nBefore sorting:")
    print_array(arr, length)
    bubble_sort2(arr, length, fptr)
    # in descending order
    print("After sorting:")
    print_array(arr, length)
    return 0
"""


def main() -> int:
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    print("Before sorting:")
    print_array(arr, length)
    bubble_sort(arr, length)
    print("After sorting:")
    print_array(arr, length)

    print("\n\nWhy Swap2(i, j) doesn't work?\n")
    i, j = 20, 24
    print(f"i = {i}, j = {j}\n")
    print("\nSwap2(i, j)")
    # The values of i and j are passed.
    swap2(i, j)
    print(f"i = {i}, j = {j}\n")

    line = inspect.currentframe().f_lineno + 2
    print(f"After completing the code in Q1-Q5 (main.py), please also uncomment line {line} in main.py:\n")
    # test_bubble_sort2()
    return 0


if __name__ == "__main__":
    main()
