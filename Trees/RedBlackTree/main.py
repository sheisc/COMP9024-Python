import math
import os
import random
import sys
import time

from red_black_tree import (RBTreeNode, NodePtrRef, Counter, set_intermediate_images, rb_tree_insert,
                            rb_tree_delete, is_rb_tree, in_order_traversal, rb_tree_black_height,
                            rb_tree_get_real_height, release_rb_tree)
from rbtree2dot import rb_tree_gen_one_image
from btree import rb_tree_to_234_tree, release_btree
from btree2dot import btree_gen_one_image

# The C version tests up to 1024 * 1024 * 16 random keys (about 2 minutes in C).
# Pure Python is roughly 50-100 times slower, so the Python port stops at 2^20 keys
# (a few minutes); the 2^22 and 2^24 rows of the table in README.md come from the C version.
MAX_NUM_OF_RANDOM_KEYS = 1024 * 1024


def print_node_info(p_node: RBTreeNode) -> None:
    print(f"{p_node.value.num_val} ", end="")
    # For debugging
    sys.stdout.flush()
    # p_node.visited = 1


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


def test_rb_tree(nums: list[int], n: int, p_cnt: Counter, check_rb_tree: int, has_output: int) -> None:
    # Create an empty binary tree ('RBTreeNodePtr root = CreateRBTree();'; &root is the NodePtrRef)
    root = NodePtrRef()
    err_cnt = 0
    assert p_cnt
    btree_cnt = 0

    set_intermediate_images(has_output)

    # print("*******************************  Testing RBTreeInsert() *******************************\n\n")
    for i in range(n):
        if has_output:
            p_cnt.value += 1
            rb_tree_gen_one_image(root.ptr, "RBTree", "images/RBTree1Insert", p_cnt.value,
                                  "Before RBTreeInsert()", nums[i])
        rb_tree_insert(root, root, nums[i], None, p_cnt)
        if check_rb_tree:
            if not is_rb_tree(root.ptr):
                err_cnt += 1

        if has_output:
            in_order_traversal(root.ptr, print_node_info)
            print()
            p_cnt.value += 1
            rb_tree_gen_one_image(root.ptr, "RBTree", "images/RBTree1Insert", p_cnt.value,
                                  "After RBTreeInsert()", nums[i])
            # convert the red-black tree to a 2-3-4 tree.
            p_node = rb_tree_to_234_tree(root.ptr)
            btree_cnt += 1
            btree_gen_one_image(p_node, "RBTree", "images/RBTree3BTree", btree_cnt)
            release_btree(p_node)

    print(f"| $2^{{{int(math.log2(n))}}}$ | {rb_tree_black_height(root.ptr)} | "
          f"{rb_tree_get_real_height(root.ptr)} |", flush=True)

    assert err_cnt == 0

    # print("*******************************  Testing RBTreeDelete() *******************************\n\n")
    for i in range(n):
        if has_output:
            p_cnt.value += 1
            rb_tree_gen_one_image(root.ptr, "RBTree", "images/RBTree2Delete", p_cnt.value,
                                  "Before RBTreeDelete()", nums[i])
        rb_tree_delete(root, root, nums[i], p_cnt)
        if check_rb_tree:
            if not is_rb_tree(root.ptr):
                err_cnt += 1
        if has_output:
            in_order_traversal(root.ptr, print_node_info)
            print()
            p_cnt.value += 1
            rb_tree_gen_one_image(root.ptr, "RBTree", "images/RBTree2Delete", p_cnt.value,
                                  "After RBTreeDelete()", nums[i])
        # p_node = rb_tree_to_234_tree(root.ptr)

    assert err_cnt == 0
    # Free the tree (garbage collected in Python)
    release_rb_tree(root.ptr)


def main() -> int:
    cnt = Counter(0)
    random.seed(time.time())

    os.system("mkdir -p diagrams")
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    nums = [50, 20, 10, 30, 40, 70, 60, 100, 90, 80]
    test_rb_tree(nums, len(nums), cnt, 1, 1)

    # random inputs
    n = 16
    while n <= MAX_NUM_OF_RANDOM_KEYS:
        indexes = [0] * n
        gen_random_indexes(indexes, n, 1)
        test_rb_tree(indexes, n, cnt, 0, 0)
        n *= 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
