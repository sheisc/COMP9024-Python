import os
import random

from bplustree import (ENABLE_OUT_OF_ORDER_TEST, KEY_VALUE_GAP_FOR_TESTING, USE_KEY_VALUE_GAP_FOR_TESTING,
                       bplustree_delete, bplustree_insert, bplustree_range_query, bplustree_traverse,
                       create_bplustree, release_bplustree)

# At least md-way
BPlusTree_MINIMUM_DEGREE = 2

MAX_N = 100000


def gen_random_indexes(indexes: list[int], n: int) -> None:
    """Randomly generate n integers in {0, 1, 2, ..., n-1} and store them in indexes one by one."""
    assert n > 0
    # Generate a sorted list {0, 1, 2, ..., n-1}
    for i in range(n):
        indexes[i] = i
    count = n
    # randomly generate an integer x in {0, 1, 2, 3, count-1},
    while count > 0:
        x = random.getrandbits(31)  # random() in C
        x %= count
        # Swap(indexes + x, indexes + count - 1)
        indexes[x], indexes[count - 1] = indexes[count - 1], indexes[x]
        count -= 1


def test_bplustree(md: int, rand_keys1: list[int], rand_keys2: list[int], n: int) -> None:
    p_bplustree = create_bplustree(md)
    max_key = 0
    # insert + traverse + range query
    for i in range(n):
        if USE_KEY_VALUE_GAP_FOR_TESTING:
            bplustree_insert(p_bplustree, rand_keys1[i], rand_keys1[i] + KEY_VALUE_GAP_FOR_TESTING)
        else:
            bplustree_insert(p_bplustree, rand_keys1[i], rand_keys1[i])
        bplustree_traverse(p_bplustree)
        if max_key < rand_keys1[i]:
            max_key = rand_keys1[i]
        bplustree_range_query(p_bplustree, 0, max_key)

    # delete + traverse + range query
    for i in range(n):
        bplustree_delete(p_bplustree, rand_keys2[i])
        bplustree_traverse(p_bplustree)
        bplustree_range_query(p_bplustree, 0, max_key)
    release_bplustree(p_bplustree)


def print_arr(arr: list[int], n: int) -> None:
    print("".join(f"{arr[i]}, " for i in range(n)))


def main() -> None:
    random.seed()  # srandom(time(NULL))

    os.system("mkdir -p diagrams")
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    if False:  # "#if 0" in the C code
        arr1 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        test_bplustree(BPlusTree_MINIMUM_DEGREE, arr1, arr1, len(arr1))

        n = 20
        arr = [i + 1 for i in range(n)]
        test_bplustree(BPlusTree_MINIMUM_DEGREE, arr, arr, n)

        rand_keys1 = [5, 9, 3, 0, 8, 1, 2, 7, 6, 4]
        rand_keys2 = [1, 5, 6, 7, 3, 0, 2, 9, 8, 4]
        test_bplustree(BPlusTree_MINIMUM_DEGREE, rand_keys1, rand_keys2, len(rand_keys1))

    arr2 = [50, 20, 10, 30, 40, 70, 60, 100, 90, 80]
    test_bplustree(BPlusTree_MINIMUM_DEGREE, arr2, arr2, len(arr2))

    if ENABLE_OUT_OF_ORDER_TEST:
        md = 2
        while md <= 256:
            n = 10
            while n <= MAX_N:
                print(f"md = {md}, n = {n}")
                rand_keys1 = [0] * n
                gen_random_indexes(rand_keys1, n)
                # print_arr(rand_keys1, n)

                rand_keys2 = [0] * n
                gen_random_indexes(rand_keys2, n)
                # print_arr(rand_keys2, n)

                test_bplustree(md, rand_keys1, rand_keys2, n)
                n *= 10
            md *= 2


if __name__ == "__main__":
    main()
