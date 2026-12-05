"""Binary search tree (insert, delete, traversals) and its visualization via Graphviz.
Python port of BiTree.c / BiTree.h."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any, Callable, Optional, TextIO

from queue_ import create_queue, queue_dequeue, queue_enqueue, queue_is_empty, release_queue

# Max length of an identifier (e.g., the name for a tree node)
MAX_ID_LEN = 127


# node value
@dataclass
class NodeValue:
    # e.g, "9000", "Node A", "Node B"
    name: str = ""
    # value of an integer, e.g., 2024
    num_val: int = 0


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


@dataclass
class BiTreeNode:
    # The value of a binary tree node:
    #   1. an integer for representing the node's value (e.g., 300),
    #   2. a string for representing its node name
    value: NodeValue = field(default_factory=NodeValue)
    # left subtree
    left_child: Optional["BiTreeNode"] = None
    # right subtree
    right_child: Optional["BiTreeNode"] = None
    # the current state when this node is pushed on the data stack (in non-recursive traversals)
    state: NodeState = NodeState.NS_FROM_UP
    # whether this node has been visited
    visited: int = 0


BiTreeNodePtr = Optional[BiTreeNode]

NodeVisitor = Callable[[BiTreeNode], None]


def create_binary_tree_node(num_val: int, node_name: Optional[str],
                            left: BiTreeNodePtr, right: BiTreeNodePtr) -> BiTreeNode:
    """Create a binary tree node."""
    p_node = BiTreeNode()
    p_node.value.num_val = num_val
    # If node_name is not specified, we use the string representation of num_val as its node name.
    if node_name is None:
        p_node.value.name = f"{num_val}"
    else:
        p_node.value.name = f"{node_name}"
    p_node.left_child = left
    p_node.right_child = right
    p_node.state = NodeState.NS_FROM_UP
    p_node.visited = 0
    return p_node


# def create_binary_tree() -> BiTreeNode:   ("#if 0" in the C code)
#     """
#            100
#           /   \\
#         98    101
#        /  \\
#      97    99
#     """
#     left_left = create_binary_tree_node(97, None, None, None)
#     left_right = create_binary_tree_node(99, None, None, None)
#     left = create_binary_tree_node(98, None, left_left, left_right)
#     right = create_binary_tree_node(101, None, None, None)
#     root = create_binary_tree_node(100, None, left, right)
#     return root


def release_binary_tree(root: BiTreeNodePtr) -> None:
    """In C, the heap memory is freed here; Python's garbage collector does it for us."""
    if root:
        release_binary_tree(root.left_child)
        release_binary_tree(root.right_child)
        root.left_child = root.right_child = None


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


def gen_one_image(root: BiTreeNodePtr, graph_name: str, file_name: str, seq_no: int) -> None:
    """Based on bi_tree_2_dot()"""
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    bi_tree_2_dot(root, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _display_visited(dot_file: TextIO, root: BiTreeNodePtr) -> None:
    if root:
        if root.visited:
            dot_file.write(f'"{root.value.name}" [color=red]\n')
        else:
            dot_file.write(f'"{root.value.name}"\n')
        _display_visited(dot_file, root.left_child)
        _display_visited(dot_file, root.right_child)


def bi_tree_2_dot(root: BiTreeNodePtr, file_path: str, graph_name: str, display_visited: int) -> None:
    """
    Dot Files

    We assume each node has a distinct key value.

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

    Force the left to right order of nodes (with invisible "hidden" nodes).

    https://stackoverflow.com/questions/29864726/force-the-left-to-right-order-of-nodes-in-graphviz
    """
    with open(file_path, "w") as dot_file:
        edge_connector_str = "->"
        dot_file.write(f"digraph {graph_name} {{\n")

        p_queue = create_queue()
        hidden_node_cnt = 0
        hidden_node_prefix = "HD"
        if root:
            queue_enqueue(p_queue, root)
            while not queue_is_empty(p_queue):
                cur_node = queue_dequeue(p_queue)
                if not cur_node.left_child and not cur_node.right_child:
                    continue

                name = cur_node.value.name
                if cur_node.left_child:
                    dot_file.write(f'"{name}" {edge_connector_str} '
                                   f'{{"{cur_node.left_child.value.name}"}} [label="L"]\n')
                    queue_enqueue(p_queue, cur_node.left_child)
                else:
                    dot_file.write(f'"{name}" {edge_connector_str} '
                                   f'{{"{hidden_node_prefix}{hidden_node_cnt}"}} [label="L"] [style=invis]\n')
                    dot_file.write(f'"{hidden_node_prefix}{hidden_node_cnt}" [style=invis]\n')
                    hidden_node_cnt += 1
                if cur_node.right_child:
                    dot_file.write(f'"{name}" {edge_connector_str} '
                                   f'{{"{cur_node.right_child.value.name}"}} [label="R"]\n')
                    queue_enqueue(p_queue, cur_node.right_child)
                else:
                    dot_file.write(f'"{name}" {edge_connector_str} '
                                   f'{{"{hidden_node_prefix}{hidden_node_cnt}"}} [label="R"] [style=invis]\n')
                    dot_file.write(f'"{hidden_node_prefix}{hidden_node_cnt}" [style=invis]\n')
                    hidden_node_cnt += 1
        release_queue(p_queue)
        # "0" [color=red]
        if display_visited:
            _display_visited(dot_file, root)
        dot_file.write("}\n")


######################## Emulating C's pointer-to-pointer (BiTreeNodePtr *) ########################

class Ref:
    """A reference to a variable holding a BiTreeNodePtr, e.g., &root in C.
    Read the pointed-to pointer with ref.value (*pNodePtr) and write it with ref.value = x."""

    def __init__(self, value: BiTreeNodePtr = None) -> None:
        self.value: BiTreeNodePtr = value


class ChildRef:
    """A reference to a child field of a node, e.g., &pNode->leftChild in C."""

    def __init__(self, node: BiTreeNode, field_name: str) -> None:
        self._node = node
        self._field = field_name

    @property
    def value(self) -> BiTreeNodePtr:
        return getattr(self._node, self._field)

    @value.setter
    def value(self, v: BiTreeNodePtr) -> None:
        setattr(self._node, self._field, v)


NodePtrRef = Any  # Ref or ChildRef


################################### Binary Search Tree ###################################

def bi_tree_insert(p_node_ptr: NodePtrRef, num_val: int, node_name: Optional[str]) -> None:
    p_node = p_node_ptr.value
    if p_node is None:
        tmp = create_binary_tree_node(num_val, node_name, None, None)
        p_node_ptr.value = tmp
    else:
        if num_val < p_node.value.num_val:
            bi_tree_insert(ChildRef(p_node, "left_child"), num_val, node_name)
        elif num_val > p_node.value.num_val:
            bi_tree_insert(ChildRef(p_node, "right_child"), num_val, node_name)
        else:
            # If num_val is already in the binary search tree, do nothing.
            pass


def bi_tree_insert2(p_node: BiTreeNodePtr, num_val: int, node_name: Optional[str]) -> BiTreeNode:
    if p_node is None:
        tmp = create_binary_tree_node(num_val, node_name, None, None)
        return tmp
    else:
        if num_val < p_node.value.num_val:
            p_node.left_child = bi_tree_insert2(p_node.left_child, num_val, node_name)
        elif num_val > p_node.value.num_val:
            p_node.right_child = bi_tree_insert2(p_node.right_child, num_val, node_name)
        else:
            # If num_val is already in the binary search tree, do nothing.
            pass
        return p_node


# ("#if 0" in the C code: complete Q1-Q5, then remove the quotes)
"""
def bi_tree_search(root: BiTreeNodePtr, num_val: int) -> BiTreeNodePtr:
    if ______Q1______:
        return ______Q2______
    elif num_val == root.value.num_val:
        return ______Q3______
    elif num_val < root.value.num_val:
        return ______Q4______
    else:  # num_val > root.value.num_val
        return ______Q5______
"""


def bi_tree_min_value_node(root: BiTreeNodePtr) -> BiTreeNodePtr:
    cur = root
    # Get the left-most node
    while cur is not None and cur.left_child is not None:
        cur = cur.left_child
    return cur


_delete_cnt = 0


def bi_tree_delete(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int) -> None:
    """
    The parameter p_root is only used for generating the image of the binary search tree.
    In this recursive function, p_node_ptr.value might point to a sub-tree in the BST.
    """
    global _delete_cnt  # "static long cnt" in C

    p_node = p_node_ptr.value
    if p_node:
        if num_val < p_node.value.num_val:
            bi_tree_delete(p_root, ChildRef(p_node, "left_child"), num_val)
        elif num_val > p_node.value.num_val:
            bi_tree_delete(p_root, ChildRef(p_node, "right_child"), num_val)
        else:
            # If the node (to be deleted) has:
            #
            #     0 child:
            #         left_child == None and right_child == None    # case 00
            #
            #     1 child:
            #         left_child == None and right_child != None    # case 01
            #         or
            #         left_child != None and right_child == None    # case 10
            #
            #     2 children:
            #         left_child != None and right_child != None    # case 11
            if p_node.left_child is None:  # case 00 and case 01
                tmp = p_node.right_child
                print(f"deleting {p_node.value.num_val}")
                p_node_ptr.value = tmp

                _delete_cnt += 1
                gen_one_image(p_root.value, "BiTreeDelete", "images/BiTreeDelete", _delete_cnt)
            elif p_node.right_child is None:  # case 10
                tmp = p_node.left_child
                print(f"deleting {p_node.value.num_val}")
                p_node_ptr.value = tmp

                _delete_cnt += 1
                gen_one_image(p_root.value, "BiTreeDelete", "images/BiTreeDelete", _delete_cnt)
            else:
                # case 11:  with two children
                # Get p_node's in-order successor, which is left-most node in its right sub-tree.
                p_successor = bi_tree_min_value_node(p_node.right_child)

                # (Swapping is done for clearer debugging output)
                # Swap the values of the node p_node and its in-order successor
                p_node.value, p_successor.value = p_successor.value, p_node.value

                # Display the inconsistent state
                _delete_cnt += 1
                gen_one_image(p_root.value, "BiTreeDelete", "images/BiTreeDelete", _delete_cnt)
                # Now, num_val is in right sub-tree. Let us recursively delete it.
                # Temporarily, the whole binary search tree is at an inconsistent state.
                # It will become consistent when the deletion is really done.
                bi_tree_delete(p_root, ChildRef(p_node, "right_child"), p_successor.value.num_val)


def bi_tree_delete2(p_node: BiTreeNodePtr, num_val: int) -> BiTreeNodePtr:
    """In this recursive function, p_node might point to a sub-tree in the BST."""
    if p_node:
        if num_val < p_node.value.num_val:
            p_node.left_child = bi_tree_delete2(p_node.left_child, num_val)
        elif num_val > p_node.value.num_val:
            p_node.right_child = bi_tree_delete2(p_node.right_child, num_val)
        else:
            # (the same 4 cases as in bi_tree_delete())
            if p_node.left_child is None:  # case 00 and case 01
                tmp = p_node.right_child
                print(f"deleting {p_node.value.num_val}")
                return tmp
            elif p_node.right_child is None:  # case 10
                tmp = p_node.left_child
                print(f"deleting {p_node.value.num_val}")
                return tmp
            else:
                # case 11:  with two children
                # Get p_node's in-order successor, which is left-most node in its right sub-tree.
                p_successor = bi_tree_min_value_node(p_node.right_child)

                # (Swapping is done for clearer debugging output)
                # Swap the values of the node p_node and its in-order successor
                p_node.value, p_successor.value = p_successor.value, p_node.value

                # Now, num_val is in right sub-tree. Let us recursively delete it.
                # Temporarily, the whole binary search tree is at an inconsistent state.
                # It will become consistent when the deletion is really done.
                p_node.right_child = bi_tree_delete2(p_node.right_child, p_successor.value.num_val)
        return p_node
    else:
        return None
