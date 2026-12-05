import inspect
import os
from types import SimpleNamespace

import bitree  # for the exercise call below (uncomment it after completing Q1-Q5)
from bitree import (BiTreeNode, BiTreeNodePtrRef, bi_tree_delete,
                    bi_tree_insert, bi_tree_min_value_node, gen_one_image,
                    in_order_traversal, release_binary_tree)


def print_node_info(p_node: BiTreeNode) -> None:
    # flush=True: for debugging (C: fflush(stdout))
    print(f"{p_node.value.name} ", end="", flush=True)
    p_node.visited = 1


def main() -> int:
    cnt = 0

    # Create an empty binary tree.
    # 'tree.root' plays the role of the C local variable 'root', and
    # 'p_root' emulates its address '&root'.
    tree = SimpleNamespace(root=None)
    p_root = BiTreeNodePtrRef(tree, "root")

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")

    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    # 'nums' contains the pre-order traversal of the following binary search tree.
    #
    #                    50
    #                 /      \
    #               20        70
    #              /  \      /  \
    #             10  30    60  100
    #                   \        /
    #                   40      90
    #                          /
    #                         80
    print("*******************************  Testing BiTreeInsert() *******************************\n\n")
    nums = [50, 20, 10, 30, 40, 70, 60, 100, 90, 80]
    for num in nums:
        bi_tree_insert(p_root, num, None)

        print(f"After inserting {num} ")

        print("*****************  InOrderTraversal() **********************")
        in_order_traversal(tree.root, print_node_info)
        print("\n")

        cnt += 1
        gen_one_image(tree.root, "BiTreeBiTreeInsert", "images/BiTreeBiTreeInsert", cnt)
    print()

    print("\n\n\n*******************************  Testing BiTreeSearch() *******************************\n\n")
    target_val = 80

    node = None
    line = inspect.currentframe().f_lineno + 2
    print(f"After completing the code in Q1-Q5 (bitree.py), please also uncomment line {line} in main.py:\n")
    # node = bitree.bi_tree_search(tree.root, target_val)
    if node:
        print(f"Found: BiTreeSearch(root, {node.value.num_val}) == {target_val}\n")
    else:
        print(f"Not Found: BiTreeSearch(root, {target_val}) == NULL\n")

    node = bi_tree_min_value_node(tree.root)

    if node:
        print(f"BiTreeMinValueNode(root) == {node.value.num_val}\n")

    print("\n\n\n*******************************  Testing BiTreeDelete() *******************************\n\n")
    cnt = 0
    gen_one_image(tree.root, "BiTreeDelete", "images/BiTreeDelete", cnt)
    for num in nums:
        bi_tree_delete(p_root, p_root, num)
        print(f"After deleting {num} ")
        print("*****************  InOrderTraversal() **********************")
        in_order_traversal(tree.root, print_node_info)
        print("\n")

        # cnt += 1
        # gen_one_image(tree.root, "BiTreeDelete", "images/BiTreeDelete", cnt)
    print()

    # Free the (emulated) heap memory
    release_binary_tree(tree.root)
    return 0


if __name__ == "__main__":
    main()
