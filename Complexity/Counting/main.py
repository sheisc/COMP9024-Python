"""Counting basic operations: examples of common time complexities.

Python port of COMP9024/Complexity/Counting/src/main.c
"""


def get_array_element(arr: list[int], n: int, i: int) -> int:
    """
    Time complexity:
        O(1)

    Get the array element at the specified index i
    """
    print("*******************  GetArrayElement(): O(1) **********************")
    assert 0 <= i < n
    return arr[i]


def get_sum(arr: list[int], n: int) -> int:
    """
    Time complexity:
        O(n)

    Get the sum of all array elements.
    """
    res = 0
    print("*******************  GetSum(): O(n) **********************")
    for i in range(n):
        res += arr[i]
    return res


def binary_search(arr: list[int], n: int, target_val: int) -> int:
    """
    Time complexity:
        O(log(n))

    Binary search, also known as half-interval search or logarithmic search,
    is a search algorithm that finds the position of a target value within a sorted array.
    It compares the target value to the middle element of the array.

    In this function, the input array should be sorted in an ascending order.

        arr[0], arr[1], ..., arr[n-1]

    @return
        the index of the array element whose value is @target_val, if found;
        otherwise, -1 is returned.

    Suppose n is 8,  where log(8) == 3

    Pass 1:

        arr[0]  arr[1]  arr[2]  arr[3]  arr[4]  arr[5]  arr[6]  arr[7]

        mid = (0 + 7) // 2 = 3

    Pass 2:

        arr[4]  arr[5]  arr[6]  arr[7]

        mid = (4 + 7) // 2 = 5

    Pass 3:
        arr[6]  arr[7]

        mid = (6 + 7) // 2 = 6

    Pass 4:
        arr[7]

        mid = (7 + 7) // 2 = 7

    At most (log(n) + 1) iterations needed in the while loop, as we always chose
    the larger half interval (worse case) in each pass.

    So, the time complexity of binary search is O(log(n)).
    """
    left = 0
    right = n - 1
    print("*******************  Binary Search: O(log(n)) **********************")

    while left <= right:
        # integer division, like (left + right) / 2 in C
        mid = (left + right) // 2
        print(f"left = {left}, mid = {mid}, right = {right}")

        if arr[mid] == target_val:
            return mid

        if arr[mid] < target_val:
            left = mid + 1
        else:
            right = mid - 1
    # Not found
    return -1


# the order of a square matrix
N = 4


def square_matrix_multiply(mat1: list[list[int]], mat2: list[list[int]], res: list[list[int]]) -> None:
    """
    O(n*n*n)

    In mathematics, a square matrix is a matrix with the same number of rows and columns.

    An n-by-n matrix is known as a square matrix of order n.
    """
    print("*******************  SquareMatrixMultiply: O(n*n*n) **********************\n\n")
    for i in range(N):
        for j in range(N):
            res[i][j] = 0
            for k in range(N):
                res[i][j] += mat1[i][k] * mat2[k][j]


mat1 = [
    [2, 0, 0, 1],
    [0, 3, 0, 2],
    [0, 0, 1, 3],
    [0, 0, 0, 1],
]

mat2 = [
    [10, 20, 30, 40],
    [10, 20, 30, 40],
    [10, 20, 30, 40],
    [1, 1, 1, 1],
]

res = [[0] * N for _ in range(N)]


def print_matrix(res: list[list[int]]) -> None:
    """
    Time complexity:

        O(n*n)
    """
    print("*******************  PrintMatrix: O(n*n) **********************")
    for i in range(N):
        for j in range(N):
            # C: printf("% 8d ", ...)  (space flag: a blank before positive numbers)
            print(f"{res[i][j]: 8d} ", end="")
        print()
    print()


def print_sub_sets(arr: list[int], n: int) -> None:
    """
    Time complexity:

        O(n*(2**n))

    To simplify, let's assume that all elements in the array arr are distinct from each other.

    arr[3] = {20, 24, 90}

    ----------------------------
    curVal      SubSet
    ----------------------------
    000         {}
    001         {20}
    010         {24}
    011         {20, 24}
    100         {90}
    101         {20, 90}
    110         {24, 90}
    111         {20, 24, 90}
    ----------------------------
    """
    print("*******************  PrintSubSets: O(n*(2**n))    **********************")
    # (1 << n) is  2**n
    max_val = 1 << n
    # The C version uses a 32-bit unsigned int, hence the limit
    assert n < 32

    for cur_val in range(max_val):  # (2**n) iterations
        print("{ ", end="")
        for i in range(n):  # n iterations
            if (cur_val & (1 << i)) != 0:
                print(f"{arr[i]} ", end="")
        print("}")


def swap(arr: list[int], a: int, b: int) -> None:
    """Swap arr[a] and arr[b] (C: swap(int *pa, int *pb))"""
    arr[a], arr[b] = arr[b], arr[a]


def print_array(arr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{arr[i]} ", end="")
    print()


def print_permutations(arr: list[int], n: int, left: int, right: int) -> None:
    """
    Time complexity:

        O(n!*n)

    Given n elements in an array arr,
    there are n! permutations and it requires O(n) time to print a permutation.

    To simplify, let's assume that all elements in the array arr are distinct from each other.
    """
    if left == right:
        print_array(arr, n)
        return
    # Depth first search in the call tree
    for i in range(left, right + 1):
        # Let arr[i] be the first element in [left, right]
        swap(arr, left, i)
        # recursively handle the (n-1) elements
        print_permutations(arr, n, left + 1, right)
        # Restore
        swap(arr, left, i)


nums = [20, 24, 90]


def main() -> None:
    sorted_arr = [10, 20, 30, 40, 50, 60, 70, 80]
    n = len(sorted_arr)

    val = get_array_element(sorted_arr, n, 0)
    print(f"val = {val}\n")

    total = get_sum(sorted_arr, n)
    print(f"sum = {total}\n")

    pos = binary_search(sorted_arr, n, 90)

    print(f"\npos = {pos}\n")

    print_matrix(mat1)

    print_matrix(mat2)

    square_matrix_multiply(mat1, mat2, res)

    print_matrix(res)

    print("\n************************************************************************")
    n = len(nums)

    print_array(nums, n)
    print()

    print_sub_sets(nums, n)

    print("\n*******************  PrintPermutations: O(n*(n!)) **********************")
    print_permutations(nums, n, 0, n - 1)
    print()

    print("\n************************************************************************")
    n = len(nums)

    print_array(nums, n)
    print()


if __name__ == "__main__":
    main()
