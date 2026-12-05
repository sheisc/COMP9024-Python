import os
import sys

import bitree  # for the exercise call below (uncomment it after completing Q1-Q5)
from bitree import (BiTreeNode, Ref, bi_tree_delete, bi_tree_delete2, bi_tree_insert, bi_tree_insert2,
                    bi_tree_min_value_node, gen_one_image, in_order_traversal, release_binary_tree)


def print_node_info(p_node: BiTreeNode) -> None:
    print(f"{p_node.value.name} ", end="")
    # For debugging
    sys.stdout.flush()
    p_node.visited = 1


def main() -> None:
    cnt = 0

    # Create an empty binary tree.
    # 'root' emulates the C variable 'BiTreeNodePtr root', so that we can pass '&root' (i.e., root itself).
    root = Ref(None)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")

    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    #  'nums' contains the pre-order traversal of the following binary search tree.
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
        bi_tree_insert(root, num, None)

        # root.value = bi_tree_insert2(root.value, num, None)

        print(f"After inserting {num} ")

        print("*****************  InOrderTraversal() **********************")
        in_order_traversal(root.value, print_node_info)
        print("\n")

        cnt += 1
        sys.stdout.flush()
        gen_one_image(root.value, "BiTreeBiTreeInsert", "images/BiTreeBiTreeInsert", cnt)
    print()

    node = None
    if False:  # "#if 0" in the C code
        print("\n\n\n*******************************  Testing BiTreeSearch() *******************************\n\n")
        target_val = 80

        print("After completing the code in Q1-Q5 (bitree.py), please also uncomment the next line in main.py:\n")
        # node = bitree.bi_tree_search(root.value, target_val)
        if node:
            print(f"Found: BiTreeSearch(root, {node.value.num_val}) == {target_val}\n")
        else:
            print(f"Not Found: BiTreeSearch(root, {target_val}) == NULL\n")

    node = bi_tree_min_value_node(root.value)

    if node:
        print(f"BiTreeMinValueNode(root) == {node.value.num_val}\n")

    print("\n\n\n*******************************  Testing BiTreeDelete() *******************************\n\n")
    cnt = 0
    sys.stdout.flush()
    gen_one_image(root.value, "BiTreeDelete", "images/BiTreeDelete", cnt)
    for num in nums:
        bi_tree_delete(root, root, num)

        # root.value = bi_tree_delete2(root.value, num)

        print(f"After deleting {num} ")
        print("*****************  InOrderTraversal() **********************")
        in_order_traversal(root.value, print_node_info)
        print("\n")

        # cnt += 1
        # gen_one_image(root.value, "BiTreeDelete", "images/BiTreeDelete", cnt)
    print()

    # Free the heap memory
    release_binary_tree(root.value)


if __name__ == "__main__":
    main()
