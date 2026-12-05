import math
import os
import random
import sys
import time

from splay_tree import (create_splay_tree, release_splay_tree, splay_tree_insert, splay_tree_search,
                        splay_tree_delete, splay_tree_print_in_order, splay_tree_get_height)
from splay_tree2dot import splay_tree_gen_one_image

MAX_COMMENT_LEN = 1024

# Same as the C version (pure Python needs roughly a minute or two for 2^20 keys)
MAX_NUM_OF_RANDOM_KEYS = 1024 * 1024

img_count = 0


def gen_random_indexes(indexes: list[int], n: int, shuffle: int) -> None:
    """
    Randomly generate n integers in {0, 1, 2, ..., n-1} and store them in indexes one by one.
    """
    assert n > 0
    # Generate a sorted list {0, 1, 2, ..., n-1}
    for i in range(n):
        indexes[i] = i
    if shuffle:
        count = n
        # randomly generate an integer x in {0, 1, 2, 3, count-1},
        while count > 0:
            x = random.getrandbits(31)
            x %= count
            indexes[x], indexes[count - 1] = indexes[count - 1], indexes[x]
            count -= 1


def test_splay_tree(nums: list[int], n: int, has_output: int) -> int:
    """Driver program to test above function"""
    global img_count
    root = create_splay_tree()
    max_ = 0

    for i in range(n):
        root = splay_tree_insert(root, nums[i])
        depth = splay_tree_get_height(root)
        if depth > max_:
            max_ = depth
        if has_output:
            splay_tree_print_in_order(root)
            print()
            sys.stdout.flush()
            comment = f"SplayTreeInsert({nums[i]})"
            splay_tree_gen_one_image(root, "SplayTree", "images/SplayTree", img_count, comment)
            img_count += 1

    for i in range(n):
        root, _ = splay_tree_search(root, nums[i])
        depth = splay_tree_get_height(root)
        if depth > max_:
            max_ = depth
        if has_output:
            splay_tree_print_in_order(root)
            print()
            sys.stdout.flush()
            comment = f"SplayTreeSearch({nums[i]})"
            splay_tree_gen_one_image(root, "SplayTree", "images/SplayTree", img_count, comment)
            img_count += 1

    for i in range(n):
        root = splay_tree_delete(root, nums[i])
        depth = splay_tree_get_height(root)
        if depth > max_:
            max_ = depth
        if has_output:
            splay_tree_print_in_order(root)
            print()
            sys.stdout.flush()
            comment = f"After SplayTreeDelete({nums[i]})"
            splay_tree_gen_one_image(root, "SplayTree", "images/SplayTree", img_count, comment)
            img_count += 1
    # | $2^{26}$ | 81|
    print(f"| $2^{{{int(math.log2(n))}}}$ | {max_} |", flush=True)
    release_splay_tree(root)
    return 0


def main() -> int:
    random.seed(time.time())
    os.system("mkdir -p diagrams")
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    nums = [50, 20, 10, 30, 40, 70, 60, 100, 90, 80]
    n = len(nums)
    test_splay_tree(nums, n, 1)

    # random inputs
    n = 16
    while n <= MAX_NUM_OF_RANDOM_KEYS:
        indexes = [0] * n
        gen_random_indexes(indexes, n, 1)
        test_splay_tree(indexes, n, 0)
        n *= 4

    return 0


if __name__ == "__main__":
    sys.exit(main())
