"""Binary tree and its traversals (Python port of src/BiTree.c / BiTree.h)."""
from __future__ import annotations

import enum
import os
from typing import Callable

from queue import (create_queue, queue_dequeue, queue_enqueue, queue_is_empty,
                   release_queue)

# Max length of an identifier (e.g., the name for a tree node)
MAX_ID_LEN = 127


# token value
class NodeValue:
    def __init__(self) -> None:
        # e.g, "9000", "Node A", "Node B"
        self.name: str = ""
        # value of an integer, e.g., 2024
        self.num_val: int = 0

    def copy(self) -> NodeValue:
        """C copies a struct by assignment; Python needs an explicit copy."""
        v = NodeValue()
        v.name, v.num_val = self.name, self.num_val
        return v


class NodeState(enum.IntEnum):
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
        # 1. an integer for representing the node's value (e.g., 300),
        # 2. a string for representing its node name
        self.value: NodeValue = NodeValue()
        # left subtree
        self.left_child: BiTreeNode | None = None
        # right subtree
        self.right_child: BiTreeNode | None = None
        # the current state when this node is pushed on the data stack (in non-recursive traversals)
        self.state: NodeState = NS_FROM_UP
        # whether this node has been visited
        self.visited: int = 0


BiTreeNodePtr = BiTreeNode | None

# C: typedef void (* NodeVisitor)(BiTreeNodePtr pNode);
NodeVisitor = Callable[[BiTreeNode], None]


class BiTreeNodePtrRef:
    """
    Emulates a C pointer to a BiTreeNodePtr (i.e., BiTreeNodePtr *pNodePtr).

    It refers to the attribute 'attr' of the object 'owner', e.g.
        BiTreeNodePtrRef(p_node, "left_child")   <==>   &pNode->leftChild
    so that the callee can modify the caller's link (C: *pNodePtr = tmp;).
    """

    def __init__(self, owner: object, attr: str) -> None:
        self.owner = owner
        self.attr = attr

    def get(self) -> BiTreeNodePtr:      # C: *pNodePtr
        return getattr(self.owner, self.attr)

    def set(self, p_node: BiTreeNodePtr) -> None:   # C: *pNodePtr = p_node
        setattr(self.owner, self.attr, p_node)


def create_binary_tree_node(num_val: int, node_name: str | None, left: BiTreeNodePtr,
                            right: BiTreeNodePtr) -> BiTreeNode:
    """Create a binary tree node."""
    p_node = BiTreeNode()
    p_node.value.num_val = num_val
    # If node_name is not specified, we use the string representation of num_val as its node name.
    if node_name is None:
        p_node.value.name = f"{num_val}"
    else:
        p_node.value.name = node_name
    p_node.left_child = left
    p_node.right_child = right
    p_node.state = NS_FROM_UP
    p_node.visited = 0
    return p_node


# The C version disables create_binary_tree() with "#if 0".
"""
def create_binary_tree() -> BiTreeNode:
    '''
           100
          /   \\
        98    101
       /  \\
     97    99
    '''
    if True:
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
"""


def release_binary_tree(root: BiTreeNodePtr) -> None:
    """In C this frees every node; in Python we just unlink them (GC frees memory)."""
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
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    bi_tree2dot(root, dot_file_name, graph_name, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _display_visited(dot_file, root: BiTreeNodePtr) -> None:
    if root:
        if root.visited:
            dot_file.write(f'"{root.value.name}" [color=red]\n')
        else:
            dot_file.write(f'"{root.value.name}"\n')
        _display_visited(dot_file, root.left_child)
        _display_visited(dot_file, root.right_child)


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

    Force the left to right order of nodes.

    https://stackoverflow.com/questions/29864726/force-the-left-to-right-order-of-nodes-in-graphviz
"""


def bi_tree2dot(root: BiTreeNodePtr, file_path: str, graph_name: str, display_visited: bool) -> None:
    # FIXME:  check sanity of the parameters.
    try:
        dot_file = open(file_path, "w")
    except OSError:
        return
    with dot_file:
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

                if cur_node.left_child:
                    dot_file.write(f'"{cur_node.value.name}" {edge_connector_str} '
                                   f'{{"{cur_node.left_child.value.name}"}} [label="L"]\n')
                    queue_enqueue(p_queue, cur_node.left_child)
                else:
                    dot_file.write(f'"{cur_node.value.name}" {edge_connector_str} '
                                   f'{{"{hidden_node_prefix}{hidden_node_cnt}"}} [label="L"] [style=invis]\n')
                    dot_file.write(f'"{hidden_node_prefix}{hidden_node_cnt}" [style=invis]\n')
                    hidden_node_cnt += 1
                if cur_node.right_child:
                    dot_file.write(f'"{cur_node.value.name}" {edge_connector_str} '
                                   f'{{"{cur_node.right_child.value.name}"}} [label="R"]\n')
                    queue_enqueue(p_queue, cur_node.right_child)
                else:
                    dot_file.write(f'"{cur_node.value.name}" {edge_connector_str} '
                                   f'{{"{hidden_node_prefix}{hidden_node_cnt}"}} [label="R"] [style=invis]\n')
                    dot_file.write(f'"{hidden_node_prefix}{hidden_node_cnt}" [style=invis]\n')
                    hidden_node_cnt += 1
        release_queue(p_queue)
        # "0" [color=red]
        if display_visited:
            _display_visited(dot_file, root)
        dot_file.write("}\n")


# ################################# Binary Search Tree #########################################

def bi_tree_insert(p_node_ptr: BiTreeNodePtrRef, num_val: int, node_name: str | None) -> None:
    p_node = p_node_ptr.get()
    if p_node is None:
        tmp = create_binary_tree_node(num_val, node_name, None, None)
        p_node_ptr.set(tmp)
    else:
        if num_val < p_node.value.num_val:
            bi_tree_insert(BiTreeNodePtrRef(p_node, "left_child"), num_val, node_name)
        elif num_val > p_node.value.num_val:
            bi_tree_insert(BiTreeNodePtrRef(p_node, "right_child"), num_val, node_name)
        else:
            # If num_val is already in the binary search tree, do nothing.
            pass


# The C version disables bi_tree_search() with "#if 0".
# Here it is kept as an unused string literal; complete Q1-Q5 and turn it into code.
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


# C: "static long cnt" inside BiTreeDelete()
_delete_cnt = 0


# The parameter p_root is only used for generating the image of the binary search tree.
# In this recursive function, p_node_ptr might refer to a sub-tree in the BST.
def bi_tree_delete(p_root: BiTreeNodePtrRef, p_node_ptr: BiTreeNodePtrRef, num_val: int) -> None:
    global _delete_cnt

    p_node = p_node_ptr.get()
    if p_node:
        if num_val < p_node.value.num_val:
            bi_tree_delete(p_root, BiTreeNodePtrRef(p_node, "left_child"), num_val)
        elif num_val > p_node.value.num_val:
            bi_tree_delete(p_root, BiTreeNodePtrRef(p_node, "right_child"), num_val)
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
                p_node_ptr.set(tmp)

                _delete_cnt += 1
                gen_one_image(p_root.get(), "BiTreeDelete", "images/BiTreeDelete", _delete_cnt)
            elif p_node.right_child is None:  # case 10
                tmp = p_node.left_child
                print(f"deleting {p_node.value.num_val}")
                p_node_ptr.set(tmp)

                _delete_cnt += 1
                gen_one_image(p_root.get(), "BiTreeDelete", "images/BiTreeDelete", _delete_cnt)
            else:
                # case 11:  with two children
                # Get p_node's in-order successor, which is left-most node in its right sub-tree.
                p_successor = bi_tree_min_value_node(p_node.right_child)

                # (Swapping is done for clearer debugging output)
                # Swap the values of the node referred to by p_node and its in-order successor
                val = p_node.value.copy()
                # Copy the successor's value (this copy is necessary)
                p_node.value = p_successor.value.copy()
                p_successor.value = val

                # Display the inconsistent state
                _delete_cnt += 1
                gen_one_image(p_root.get(), "BiTreeDelete", "images/BiTreeDelete", _delete_cnt)
                # Now, num_val is in right sub-tree. Let us recursively delete it.
                # Temporarily, the whole binary search tree is at an inconsistent state.
                # It will become consistent when the deletion is really done.
                bi_tree_delete(p_root, BiTreeNodePtrRef(p_node, "right_child"), p_successor.value.num_val)
