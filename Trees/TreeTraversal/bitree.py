"""
    Binary tree traversals (Python port of BiTree.h / BiTree.c).
"""
from __future__ import annotations
import os
from enum import IntEnum
from typing import Callable, Optional, TextIO

from stack import create_stack, release_stack, stack_push, stack_pop, stack_peek, stack_is_empty
from queue_ import create_queue, release_queue, queue_enqueue, queue_dequeue, queue_is_empty

# Max length of an identifier (e.g., the name for a tree node)
MAX_ID_LEN = 127


class NodeValue:
    def __init__(self) -> None:
        # e.g, "9000", "Node A", "Node B"
        self.name = ""
        # value of an integer, e.g., 2024
        self.num_val = 0


class NodeState(IntEnum):
    """
    During the depth-first traversal of a binary tree,
    there are three times we arrive at a binary tree node:

    (1) from its parent
    (2) from its left child
    (3) from its right child

    We can use the following node states to represent different stages
    when we walk through a binary tree node in a non-recursive algorithm.


                 |
                 |  NS_FROM_UP
                 |
                 v
          ----------------
          |              |
          | BiTree Node  |
          ----------------
                ^  ^
               /    \\
              /      \\
             /        \\
    NS_FROM_LEFT        NS_FROM_RIGHT

    It is a simple finite-state machine, with the following state transition:

     NS_FROM_UP  --->  NS_FROM_LEFT  ---> NS_FROM_RIGHT

    For more information about the finite-state machine (Finite Automata, including DFA/NFA),
    please refer to COMP9102 (Programming Languages and Compilers).

    For a non-recursive pre-order traversal,
      we need to visit the top node on the stack when it is at state NS_FROM_UP.
    For a non-recursive in-order traversal,
      we need to visit the top node on the stack when it is at state NS_FROM_LEFT.
    For a non-recursive post-order traversal,
      we need to visit the top node on the stack when it is at state NS_FROM_RIGHT.
    """
    NS_FROM_UP = 0
    NS_FROM_LEFT = 1
    NS_FROM_RIGHT = 2


NS_FROM_UP = NodeState.NS_FROM_UP
NS_FROM_LEFT = NodeState.NS_FROM_LEFT
NS_FROM_RIGHT = NodeState.NS_FROM_RIGHT


class BiTreeNode:
    def __init__(self) -> None:
        # The value of a binary tree node:
        #  1. an integer for representing the node's value (e.g., 300),
        #  2. a string for representing its node name
        self.value = NodeValue()
        # left subtree
        self.left_child: Optional[BiTreeNode] = None
        # right subtree
        self.right_child: Optional[BiTreeNode] = None
        # the current state when this node is pushed on the data stack (in non-recursive traversals)
        self.state = NS_FROM_UP
        # whether this node has been visited
        self.visited = 0


BiTreeNodePtr = Optional[BiTreeNode]
NodeVisitor = Callable[[BiTreeNode], None]


def create_binary_tree_node(num_val: int, node_name: Optional[str],
                            left: BiTreeNodePtr, right: BiTreeNodePtr) -> BiTreeNode:
    """Create a binary tree node."""
    p_node = BiTreeNode()
    p_node.value.num_val = num_val
    # If node_name is not specified, we use the string representation of num_val as its node name.
    if node_name is None:
        p_node.value.name = f"{num_val}"[:MAX_ID_LEN - 1]
    else:
        p_node.value.name = node_name[:MAX_ID_LEN - 1]
    p_node.left_child = left
    p_node.right_child = right
    p_node.state = NS_FROM_UP
    p_node.visited = 0
    return p_node


def create_binary_tree() -> BiTreeNode:
    """
           100
          /   \\
        98    101
       /  \\
     97    99
    """
    if True:
        # To be simple, let's manually create the binary tree.
        left_left = create_binary_tree_node(97, None, None, None)
        left_right = create_binary_tree_node(99, None, None, None)
        left = create_binary_tree_node(98, None, left_left, left_right)
        right = create_binary_tree_node(101, None, None, None)
        root = create_binary_tree_node(100, None, left, right)
    else:
        left_left = create_binary_tree_node(97, "Node A", None, None)
        left_right = create_binary_tree_node(99, "Node C", None, None)
        left = create_binary_tree_node(98, "Node B", left_left, left_right)
        right = create_binary_tree_node(101, "Node E", None, None)
        root = create_binary_tree_node(100, "Node D", left, right)
    return root


def release_binary_tree(root: BiTreeNodePtr) -> None:
    # In C, this frees every node (post-order). Python's garbage collector does it for us.
    if root:
        release_binary_tree(root.left_child)
        release_binary_tree(root.right_child)
        root.left_child = root.right_child = None


def reset_node_state(root: BiTreeNodePtr) -> None:
    if root:
        reset_node_state(root.left_child)
        reset_node_state(root.right_child)
        root.visited = 0


def pre_order_traversal(root: BiTreeNodePtr, visit: NodeVisitor) -> None:
    if root:
        visit(root)
        pre_order_traversal(root.left_child, visit)
        pre_order_traversal(root.right_child, visit)


def in_order_traversal(root: BiTreeNodePtr, visit: NodeVisitor) -> None:
    if root:
        in_order_traversal(root.left_child, visit)
        visit(root)
        in_order_traversal(root.right_child, visit)


def post_order_traversal(root: BiTreeNodePtr, visit: NodeVisitor) -> None:
    if root:
        post_order_traversal(root.left_child, visit)
        post_order_traversal(root.right_child, visit)
        visit(root)


# emulate the 'static long cnt' local variables in C
_pre_order_cnt = 0
_post_order_cnt = 0


def pre_order_traversal2(root: BiTreeNodePtr, visit: NodeVisitor) -> None:
    global _pre_order_cnt

    if root:
        p_stack = create_stack()
        root.state = NS_FROM_UP

        gen_one_image(root, "PreOrderTraversal2", "images/PreOrderTraversal2", _pre_order_cnt)

        stack_push(p_stack, root)
        while not stack_is_empty(p_stack):
            cur_node = stack_peek(p_stack)
            if cur_node.state == NS_FROM_UP:
                visit(cur_node)
                _pre_order_cnt += 1
                gen_one_image(root, "PreOrderTraversal2", "images/PreOrderTraversal2", _pre_order_cnt)
                # When cur_node becomes the top node again, it means we have visited its left sub-tree.
                cur_node.state = NS_FROM_LEFT
                # Push its left child (if existing)
                if cur_node.left_child:
                    cur_node.left_child.state = NS_FROM_UP
                    stack_push(p_stack, cur_node.left_child)
            elif cur_node.state == NS_FROM_LEFT:
                # When cur_node becomes the top node again, it means we have visited its right sub-tree.
                cur_node.state = NS_FROM_RIGHT
                if cur_node.right_child:
                    cur_node.right_child.state = NS_FROM_UP
                    stack_push(p_stack, cur_node.right_child)
            elif cur_node.state == NS_FROM_RIGHT:
                # We can pop the node now
                stack_pop(p_stack)
        release_stack(p_stack)


# Like '#if 0' in the C code, this exercise is disabled (the blanks are not valid Python).
#
#     Please complete the code in Q1-Q5.
#
#     Non-recursive in-order traversal.
#
# def in_order_traversal2(root: BiTreeNodePtr, visit: NodeVisitor) -> None:
#     if root:
#         p_stack = create_stack()
#         root.state = NS_FROM_UP
#
#         stack_push(p_stack, root)
#         while not stack_is_empty(p_stack):
#             cur_node = stack_peek(p_stack)
#
#             if cur_node.state == NS_FROM_UP:
#                 ______Q1______
#                 if cur_node.left_child:
#                     ______Q2______
#                     stack_push(p_stack, cur_node.left_child)
#             elif cur_node.state == NS_FROM_LEFT:
#                 ______Q3______
#                 ______Q4______
#                 if cur_node.right_child:
#                     cur_node.right_child.state = NS_FROM_UP
#                     stack_push(p_stack, cur_node.right_child)
#             elif cur_node.state == NS_FROM_RIGHT:
#                 ______Q5______
#         release_stack(p_stack)


def post_order_traversal2(root: BiTreeNodePtr, visit: NodeVisitor) -> None:
    global _post_order_cnt

    if root:
        p_stack = create_stack()
        root.state = NS_FROM_UP

        gen_one_image(root, "PostOrderTraversal2", "images/PostOrderTraversal2", _post_order_cnt)

        stack_push(p_stack, root)
        while not stack_is_empty(p_stack):
            cur_node = stack_peek(p_stack)
            if cur_node.state == NS_FROM_UP:
                # When cur_node becomes the top node again, it means we have visited its left sub-tree.
                cur_node.state = NS_FROM_LEFT
                # Push its left child (if existing)
                if cur_node.left_child:
                    cur_node.left_child.state = NS_FROM_UP
                    stack_push(p_stack, cur_node.left_child)
            elif cur_node.state == NS_FROM_LEFT:
                # when cur_node becomes the top node again, it means we have visited its right sub-tree.
                cur_node.state = NS_FROM_RIGHT
                # Push its right child (if existing)
                if cur_node.right_child:
                    cur_node.right_child.state = NS_FROM_UP
                    stack_push(p_stack, cur_node.right_child)
            elif cur_node.state == NS_FROM_RIGHT:
                visit(cur_node)
                _post_order_cnt += 1
                gen_one_image(root, "PostOrderTraversal2", "images/PostOrderTraversal2", _post_order_cnt)
                # We can pop the node now
                stack_pop(p_stack)
        release_stack(p_stack)


def non_recursive_traversal(root: BiTreeNodePtr, visit: NodeVisitor, when_to_visit: NodeState) -> None:
    """3-in-1 non-recursive traversal"""
    if root:
        p_stack = create_stack()
        root.state = NS_FROM_UP

        stack_push(p_stack, root)
        while not stack_is_empty(p_stack):
            cur_node = stack_peek(p_stack)
            if cur_node.state == when_to_visit:
                visit(cur_node)
            if cur_node.state == NS_FROM_UP:
                # When cur_node becomes the top node again, it means we have visited its left sub-tree.
                cur_node.state = NS_FROM_LEFT
                # Push its left child (if existing)
                if cur_node.left_child:
                    cur_node.left_child.state = NS_FROM_UP
                    stack_push(p_stack, cur_node.left_child)
            elif cur_node.state == NS_FROM_LEFT:
                # when cur_node becomes the top node again, it means we have visited its right sub-tree.
                cur_node.state = NS_FROM_RIGHT
                # Push its right child (if existing)
                if cur_node.right_child:
                    cur_node.right_child.state = NS_FROM_UP
                    stack_push(p_stack, cur_node.right_child)
            elif cur_node.state == NS_FROM_RIGHT:
                # We can pop the node now
                stack_pop(p_stack)
        release_stack(p_stack)


def gen_one_image(root: BiTreeNodePtr, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    bitree2dot(root, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _display_visited(dot_file: TextIO, root: BiTreeNodePtr) -> None:
    if root:
        if root.visited:
            dot_file.write(f"\"{root.value.name}\" [color=red]\n")
        _display_visited(dot_file, root.left_child)
        _display_visited(dot_file, root.right_child)


def bitree2dot(root: BiTreeNodePtr, file_path: str, graph_name: str, display_visited: int) -> None:
    """
    Dot Files

    We simple assume each node has a distinct key value.

          100
         /   \\
       98    101
      /  \\
    97    99

    digraph OutBiTree {
    "100" -> {"98"} [label="L"]
    "100" -> {"101"} [label="R"]
    "98" -> {"97"} [label="L"]
    "98" -> {"99"} [label="R"]
    "97" [color=red]
    }

    Force the left to right order of nodes.

    https://stackoverflow.com/questions/29864726/force-the-left-to-right-order-of-nodes-in-graphviz
    """
    with open(file_path, "w") as dot_file:
        edge_connector_str = "->"
        dot_file.write(f"digraph {graph_name} {{\n")

        p_queue = create_queue()
        if root:
            queue_enqueue(p_queue, root)
            while not queue_is_empty(p_queue):
                cur_node = queue_dequeue(p_queue)
                if cur_node.left_child:
                    dot_file.write(f"\"{cur_node.value.name}\" {edge_connector_str} "
                                   f"{{\"{cur_node.left_child.value.name}\"}} [label=\"L\"]\n")
                    queue_enqueue(p_queue, cur_node.left_child)
                if cur_node.right_child:
                    dot_file.write(f"\"{cur_node.value.name}\" {edge_connector_str} "
                                   f"{{\"{cur_node.right_child.value.name}\"}} [label=\"R\"]\n")
                    queue_enqueue(p_queue, cur_node.right_child)
        release_queue(p_queue)
        # "0" [color=red]
        if display_visited:
            _display_visited(dot_file, root)
        dot_file.write("}\n")
