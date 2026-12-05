"""
    Bubble Sort (Python port of src/BubbleSort.c)
"""


def swap(arr: list[int], a: int, b: int) -> None:
    """
    Swap the values of the two elements arr[a] and arr[b].

    In C, Swap(int *pa, int *pb) receives the addresses of two int variables.
    Python has no pointers, so we pass the (mutable) list and the two indices.
    """
    tmp = arr[a]
    arr[a] = arr[b]
    arr[b] = tmp


def swap2(a: int, b: int) -> None:
    """
    Why swap2(a, b) doesn't work?

      Only the values of the two parameters a and b are swapped.
      (In Python, the local names a and b are re-bound; the caller's variables are untouched.)
    """
    print(f"a = {a}, b = {b}")
    tmp = a
    a = b
    b = tmp
    print(f"a = {a}, b = {b}")


def print_array(ptr: list[int], n: int) -> None:
    """
    Print the values of the first n elements of the list ptr:

        ptr[0],  ptr[1],    ptr[2],    ...,  ptr[n-1]
    """
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def bubble_sort(ptr: list[int], n: int) -> None:
    """
    Bubble sort the n numbers in ptr.
    The elements are sorted in an ascending order (from the least to the greatest).
    """
    #   1. i_max represents the max value of i in a pass
    #         (in the following "if ptr[i] > ptr[i+1]")
    #
    #   2. (n-1) passes needed in Bubble Sort
    for i_max in range(n - 2, -1, -1):  # (n-1) passes

        # print() is quite useful in observing the behavior of a program
        print(f"............... iMax = {i_max} ...............\n")
        print_array(ptr, i_max + 2)
        print("\n")

        # i is in [0, i_max] in the current pass
        for i in range(i_max + 1):
            if ptr[i] > ptr[i + 1]:
                swap(ptr, i, i + 1)

                print(f"After swapping ptr[{i}] and ptr[{i + 1}]:")
                print_array(ptr, i_max + 2)
                print()


def main() -> None:
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    print("Before sorting:")
    print_array(arr, length)
    bubble_sort(arr, length)
    print("After sorting:")
    print_array(arr, length)

    print("\n\nWhy Swap2(i, j) doesn't work?\n")
    i = 20
    j = 24
    print(f"i = {i}, j = {j}\n")
    print("\nSwap2(i, j)")
    # The values of i and j are passed.
    swap2(i, j)
    print(f"i = {i}, j = {j}\n")


if __name__ == "__main__":
    main()
