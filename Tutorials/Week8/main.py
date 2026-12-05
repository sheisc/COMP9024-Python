import inspect
import os

import bitree  # for the exercise call below (uncomment it after completing Q1-Q5)
from bitree import (BiTreeNode, create_binary_tree, post_order_traversal,
                    post_order_traversal2, pre_order_traversal,
                    pre_order_traversal2, in_order_traversal,
                    release_binary_tree, reset_node_state)


def print_node_info(p_node: BiTreeNode) -> None:
    print(f"Visiting {p_node.value.name}")
    p_node.visited = 1


def main() -> int:
    # Create a binary tree
    root = create_binary_tree()

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")

    # remove the *.dot and *.png files in the directory 'images'
    # os.system("rm -f images/*.dot images/*.png")

    # gen_one_image(root, "OurBiTree", "images/OurBiTree", 0)

    print("*****************  PreOrderTraversal() **********************")
    pre_order_traversal(root, print_node_info)
    print("\n")

    print("*****************  InOrderTraversal() **********************")
    in_order_traversal(root, print_node_info)
    print("\n")

    print("*****************  PostOrderTraversal() **********************")
    post_order_traversal(root, print_node_info)
    print("\n")

    print("*****************  PreOrderTraversal2() **********************")
    reset_node_state(root)
    pre_order_traversal2(root, print_node_info)
    print("\n")

    print("*****************  InOrderTraversal2() **********************")
    reset_node_state(root)
    line = inspect.currentframe().f_lineno + 2
    print(f"After completing the code in Q1-Q5 (bitree.py), please also uncomment line {line} in main.py:\n")
    # bitree.in_order_traversal2(root, print_node_info)
    print("\n")

    print("*****************  PostOrderTraversal2() **********************")
    reset_node_state(root)
    post_order_traversal2(root, print_node_info)
    print("\n")

    # Free the (emulated) heap memory
    release_binary_tree(root)
    return 0


if __name__ == "__main__":
    main()
