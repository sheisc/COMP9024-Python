import os
import random
import sys
import time

from red_black_tree import (create_rb_tree, release_rb_tree, rb_tree_insert, rb_tree_delete,
                            rb_tree_print_in_order, is_rb_tree,
                            get_left_rotation_count, get_right_rotation_count)
from rbtree2dot import rb_tree_gen_one_image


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


img_count = 0


def test_rb_tree(nums: list[int], n: int, check_rb_tree: int, has_output: int) -> None:
    global img_count
    p_rb_tree = create_rb_tree()

    for i in range(n):
        rb_tree_insert(p_rb_tree, nums[i])
        if check_rb_tree:
            assert is_rb_tree(p_rb_tree)
        if has_output:
            rb_tree_print_in_order(p_rb_tree)
            rb_tree_gen_one_image(p_rb_tree, "RBTree", "images/RBTree", img_count)
            img_count += 1
    for i in range(n):
        rb_tree_delete(p_rb_tree, nums[i])
        if check_rb_tree:
            assert is_rb_tree(p_rb_tree)
        if has_output:
            rb_tree_print_in_order(p_rb_tree)
            rb_tree_gen_one_image(p_rb_tree, "RBTree", "images/RBTree", img_count)
            img_count += 1

    release_rb_tree(p_rb_tree)


def print_arr(arr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{arr[i]},", end="")
    print()


def main() -> int:
    random.seed(time.time())

    os.system("mkdir -p diagrams")
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    nums = [50, 20, 10, 30, 40, 70, 60, 100, 90, 80]
    n = len(nums)
    test_rb_tree(nums, n, 1, 1)

    if True:
        # random inputs
        n = 100000
        indexes = [0] * n
        gen_random_indexes(indexes, n, 1)
        # print_arr(indexes, n)
        test_rb_tree(indexes, n, 0, 0)

    # statistics
    print(f"GetLeftRotationCount(): {get_left_rotation_count()}")
    print(f"GetRightRotationCount(): {get_right_rotation_count()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
