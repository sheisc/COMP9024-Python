import os
import sys

from bitree import (BiTreeNode, NodePtrRef, Counter, bitree_insert, bitree_delete,
                    in_order_traversal, gen_one_image, release_binary_tree)


def print_node_info(p_node: BiTreeNode) -> None:
    print(f"{p_node.value.name} ", end="")
    # For debugging
    sys.stdout.flush()
    # p_node.visited = 1


def test_avl_tree(nums: list[int], n: int, p_cnt: Counter) -> None:
    # Create an empty binary tree ('BiTreeNodePtr root = NULL;' in C; &root is the NodePtrRef)
    root = NodePtrRef()
    assert p_cnt

    print("*******************************  Testing BiTreeInsert() *******************************\n\n")
    for i in range(n):
        bitree_insert(root, root, nums[i], None, p_cnt)

        print(f"After inserting {nums[i]} ")

        print("----------------  InOrderTraversal() ----------------")
        in_order_traversal(root.ptr, print_node_info)
        print("\n-----------------------------------------------------\n")

        p_cnt.value += 1
        gen_one_image(root.ptr, "BiTreeBiTreeInsert", "images/BiTreeBiTreeInsert", p_cnt.value)

    print("\n\n\n*******************************  Testing BiTreeDelete() *******************************\n\n")

    gen_one_image(root.ptr, "BiTreeDelete", "images/BiTreeDelete", p_cnt.value)
    for i in range(n):
        bitree_delete(root, root, nums[i], p_cnt)
        print(f"After deleting {nums[i]} ")
        print("----------------  InOrderTraversal() ----------------")
        in_order_traversal(root.ptr, print_node_info)
        print("\n-----------------------------------------------------\n")

        p_cnt.value += 1
        gen_one_image(root.ptr, "BiTreeDelete", "images/BiTreeDelete", p_cnt.value)
    print()

    # Free the tree (garbage collected in Python)
    release_binary_tree(root.ptr)


def main() -> int:
    cnt = Counter(0)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")

    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    nums = [50, 20, 10, 30, 40, 70, 60, 100, 90, 80]
    # nums = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    test_avl_tree(nums, len(nums), cnt)

    ll_nums = [30, 20, 10]
    test_avl_tree(ll_nums, len(ll_nums), cnt)

    rr_nums = [10, 20, 30]
    test_avl_tree(rr_nums, len(rr_nums), cnt)

    lr_nums = [30, 10, 20]
    test_avl_tree(lr_nums, len(lr_nums), cnt)

    rl_nums = [10, 30, 20]
    test_avl_tree(rl_nums, len(rl_nums), cnt)

    nums201030 = [20, 10, 30]
    test_avl_tree(nums201030, len(nums201030), cnt)

    nums203010 = [20, 30, 10]
    test_avl_tree(nums203010, len(nums203010), cnt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
