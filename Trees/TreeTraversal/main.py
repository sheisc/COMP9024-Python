import os
import sys

from bitree import (BiTreeNode, create_binary_tree, release_binary_tree, reset_node_state,
                    pre_order_traversal, in_order_traversal, post_order_traversal,
                    pre_order_traversal2, post_order_traversal2, non_recursive_traversal,
                    NS_FROM_UP, NS_FROM_LEFT, NS_FROM_RIGHT)


def print_node_info(p_node: BiTreeNode) -> None:
    print(f"Visiting {p_node.value.name}")
    p_node.visited = 1


def main() -> int:
    # Create a binary tree
    root = create_binary_tree()

    # create a sub-directory 'images' (if it is not present) in the current directory
    sys.stdout.flush()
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

    print("*****************  PostOrderTraversal2() **********************")
    reset_node_state(root)
    post_order_traversal2(root, print_node_info)
    print("\n")

    print("*****************  NonRecursiveTraversal(Preorder) **********************")
    non_recursive_traversal(root, print_node_info, NS_FROM_UP)
    print("\n")

    print("*****************  NonRecursiveTraversal(Inorder) **********************")
    non_recursive_traversal(root, print_node_info, NS_FROM_LEFT)
    print("\n")

    print("*****************  NonRecursiveTraversal(Postorder) **********************")
    non_recursive_traversal(root, print_node_info, NS_FROM_RIGHT)
    print("\n")

    # Free the tree (garbage collected in Python)
    release_binary_tree(root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
