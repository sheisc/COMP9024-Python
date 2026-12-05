"""A binary tree and its visualization via Graphviz. Python port of BiTree.c / BiTree.h."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable, Optional, TextIO

from queue_ import create_queue, queue_dequeue, queue_enqueue, queue_is_empty, release_queue

# Max length of an identifier (e.g., the name for a tree node)
MAX_ID_LEN = 127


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
    # the current state when this node is pushed on the data stack (in non-recursive DFS traversals)
    state: NodeState = NodeState.NS_FROM_UP
    # whether this node has been visited
    visited: int = 0


BiTreeNodePtr = Optional[BiTreeNode]

NodeVisitor = Callable[[BiTreeNode], None]


def create_binary_tree_node(num_val: int, node_name: Optional[str],
                            left: BiTreeNodePtr, right: BiTreeNodePtr) -> BiTreeNode:
    """Create a binary tree node"""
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


def create_binary_tree() -> BiTreeNode:
    """
           100
          /   \\
        98    101
       /  \\
     97    99
    """
    if True:  # "#if 1" in C
        # To be simple, let's manually create the binary tree.
        left_left = create_binary_tree_node(97, None, None, None)
        left_right = create_binary_tree_node(99, None, None, None)
        left = create_binary_tree_node(98, None, left_left, left_right)
        right = create_binary_tree_node(101, None, None, None)
        root = create_binary_tree_node(100, None, left, right)
    else:
        # To be simple, let's manually create the binary tree.
        left_left = create_binary_tree_node(97, "Node A", None, None)
        left_right = create_binary_tree_node(99, "Node C", None, None)
        left = create_binary_tree_node(98, "Node B", left_left, left_right)
        right = create_binary_tree_node(101, "Node E", None, None)
        root = create_binary_tree_node(100, "Node D", left, right)
    return root


def release_binary_tree(root: BiTreeNodePtr) -> None:
    """In C, the heap memory is freed here; Python's garbage collector does it for us."""
    if root:
        release_binary_tree(root.left_child)
        release_binary_tree(root.right_child)
        root.left_child = root.right_child = None


def gen_one_image(root: BiTreeNodePtr, graph_name: str, file_name: str, seq_no: int) -> None:
    """Based on bi_tree_2_dot()"""
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    bi_tree_2_dot(root, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    print(command, flush=True)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _display_visited(dot_file: TextIO, root: BiTreeNodePtr) -> None:
    if root:
        if root.visited:
            dot_file.write(f'"{root.value.name}" [color=red]\n')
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

    digraph OurBiTree {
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
                    dot_file.write(f'"{cur_node.value.name}" {edge_connector_str} '
                                   f'{{"{cur_node.left_child.value.name}"}} [label="L"]\n')
                    queue_enqueue(p_queue, cur_node.left_child)
                if cur_node.right_child:
                    dot_file.write(f'"{cur_node.value.name}" {edge_connector_str} '
                                   f'{{"{cur_node.right_child.value.name}"}} [label="R"]\n')
                    queue_enqueue(p_queue, cur_node.right_child)
        release_queue(p_queue)
        # "0" [color=red]
        if display_visited:
            _display_visited(dot_file, root)
        dot_file.write("}\n")
