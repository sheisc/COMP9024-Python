"""
    AVL tree (self-balancing binary search tree); Python port of BiTree.h / BiTree.c.

    About pointers to pointers (BiTreeNodePtr *pNodePtr in C)
    ---------------------------------------------------------
    The C functions receive the ADDRESS of a pointer (e.g., &root or &pNode->leftChild),
    so that they can make that pointer refer to another node (e.g., after a rotation).
    Python has no '&', so we emulate such an address with a NodePtrRef object, which
    remembers WHERE the pointer is stored (an object and the name of its field):

        C:       BiTreeNodePtr *pNodePtr = &pNode->leftChild;   *pNodePtr = pNodeA;
        Python:  p_node_ptr = NodePtrRef(p_node, "left_child"); p_node_ptr.ptr = p_node_a
"""
from __future__ import annotations
import os
import sys
from enum import IntEnum
from typing import Any, Callable, Optional, TextIO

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

    (See TreeTraversal for the details of this simple finite-state machine:
     NS_FROM_UP  --->  NS_FROM_LEFT  ---> NS_FROM_RIGHT)
    """
    NS_FROM_UP = 0
    NS_FROM_LEFT = 1
    NS_FROM_RIGHT = 2


NS_FROM_UP = NodeState.NS_FROM_UP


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
        #
        self.height = 1


BiTreeNodePtr = Optional[BiTreeNode]
NodeVisitor = Callable[[BiTreeNode], None]


class NodePtrRef:
    """
    Emulates 'BiTreeNodePtr *' (the address of a BiTreeNodePtr variable or field).

    NodePtrRef(node, "left_child")  ~  &node->leftChild
    NodePtrRef()                    ~  &root   (a standalone pointer variable, initially NULL)
    """
    __slots__ = ("owner", "field")

    def __init__(self, owner: Any = None, field: str = "_value") -> None:
        if owner is None:
            owner = _Box()
        self.owner = owner
        self.field = field

    @property
    def ptr(self) -> BiTreeNodePtr:
        # *pNodePtr
        return getattr(self.owner, self.field)

    @ptr.setter
    def ptr(self, node: BiTreeNodePtr) -> None:
        # *pNodePtr = node
        setattr(self.owner, self.field, node)


class _Box:
    """A standalone pointer variable (e.g., 'BiTreeNodePtr root = NULL;' in C)."""
    __slots__ = ("_value",)

    def __init__(self) -> None:
        self._value: BiTreeNodePtr = None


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
    p_node.height = 1
    return p_node


def release_binary_tree(root: BiTreeNodePtr) -> None:
    # In C, this frees every node. Python's garbage collector does it for us.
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

    bitree2dot(root, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


def _node_label(node: BiTreeNode) -> str:
    return f"{node.value.name}_H={node.height}_B={bitree_balance_factor(node)}"


def _display_visited(dot_file: TextIO, root: BiTreeNodePtr) -> None:
    if root:
        if root.visited:
            dot_file.write(f"\"{_node_label(root)}\" [color=red]\n")
        else:
            dot_file.write(f"\"{_node_label(root)}\"\n")
        _display_visited(dot_file, root.left_child)
        _display_visited(dot_file, root.right_child)


def bitree2dot(root: BiTreeNodePtr, file_path: str, graph_name: str, display_visited: int) -> None:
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

                if cur_node.left_child:
                    dot_file.write(f"\"{_node_label(cur_node)}\" {edge_connector_str} "
                                   f"{{\"{_node_label(cur_node.left_child)}\"}} [label=\"L\"]\n")
                    queue_enqueue(p_queue, cur_node.left_child)
                else:
                    dot_file.write(f"\"{_node_label(cur_node)}\" {edge_connector_str} "
                                   f"{{\"{hidden_node_prefix}{hidden_node_cnt}\"}} [label=\"L\"] [style=invis]\n")
                    dot_file.write(f"\"{hidden_node_prefix}{hidden_node_cnt}\" [style=invis]\n")
                    hidden_node_cnt += 1

                if cur_node.right_child:
                    dot_file.write(f"\"{_node_label(cur_node)}\" {edge_connector_str} "
                                   f"{{\"{_node_label(cur_node.right_child)}\"}} [label=\"R\"]\n")
                    queue_enqueue(p_queue, cur_node.right_child)
                else:
                    dot_file.write(f"\"{_node_label(cur_node)}\" {edge_connector_str} "
                                   f"{{\"{hidden_node_prefix}{hidden_node_cnt}\"}} [label=\"R\"] [style=invis]\n")
                    dot_file.write(f"\"{hidden_node_prefix}{hidden_node_cnt}\" [style=invis]\n")
                    hidden_node_cnt += 1
        release_queue(p_queue)
        # "0" [color=red]
        if display_visited:
            _display_visited(dot_file, root)
        dot_file.write("}\n")


# ################################# Binary Search Tree #########################################

def get_max(h1: int, h2: int) -> int:
    return h1 if h1 > h2 else h2


def bitree_height(root: BiTreeNodePtr) -> int:
    if root:
        return root.height
    else:
        return 0


def _update_height(root: BiTreeNodePtr) -> None:
    if root:
        max_ = get_max(bitree_height(root.left_child), bitree_height(root.right_child))
        root.height = max_ + 1


def bitree_balance_factor(root: BiTreeNodePtr) -> int:
    if root:
        return bitree_height(root.left_child) - bitree_height(root.right_child)
    else:
        return 0


def bitree_right_rotate(p_node_ptr: NodePtrRef) -> None:
    """
------------------------------------------------------------------------
  Before rotation                           After right rotation
------------------------------------------------------------------------
      *pNodePtr                                *pNodePtr
          .                                        .
          .                                        .
          .                                        .
          V                                        V
        NodeC                                    NodeA
       /                                         /    \\
    NodeA                                     Node0   NodeC
    /   \\                                             /
 Node0   NodeB (or None)                            NodeB (or None)
------------------------------------------------------------------------
    """
    p_node_c = p_node_ptr.ptr
    p_node_a = p_node_c.left_child
    p_node_b = p_node_a.right_child

    p_node_a.right_child = p_node_c
    p_node_c.left_child = p_node_b
    # NodeC's height should be updated before NodeA's height
    _update_height(p_node_c)
    _update_height(p_node_a)
    # Let *pNodePtr point to NodeA
    p_node_ptr.ptr = p_node_a


def bitree_left_rotate(p_node_ptr: NodePtrRef) -> None:
    """
-----------------------------------------------------------------------
  Before rotation                After left rotation
-----------------------------------------------------------------------
      *pNodePtr                     *pNodePtr
          .                             .
          .                             .
          .                             .
          V                             V
        NodeA                         NodeC
            \\                         /   \\
           NodeC                  NodeA   Node0
           /   \\                      \\
       NodeB   Node0                  NodeB
     (or None)                        (or None)
-----------------------------------------------------------------------
    """
    p_node_a = p_node_ptr.ptr
    p_node_c = p_node_a.right_child
    p_node_b = p_node_c.left_child

    p_node_c.left_child = p_node_a
    p_node_a.right_child = p_node_b
    # NodeA's height should be updated before NodeC's height
    _update_height(p_node_a)
    _update_height(p_node_c)
    # Let *pNodePtr point to NodeC
    p_node_ptr.ptr = p_node_c


class Counter:
    """Emulates 'long *pCnt' (a counter shared by reference)."""
    def __init__(self, value: int = 0) -> None:
        self.value = value


def _bitree_self_balance(p_root: NodePtrRef, p_node_ptr: NodePtrRef, p_cnt: Counter,
                         graph_name: str, file_name: str) -> None:
    """
    Rotate the subtree pointed to by *pNodePtr when necessary.

    p_root and p_cnt are used in generating images for visualizing the algorithms.

    We define:

    The balance factor of a tree node:

        BalanceFactor(pNode) = Height(pNode->left) - Height(pNode->right)

    The height of a empty tree (pNode == None) is 0.
    BTW, some people define the height of the node (pointed to by pNode) to be -1 when pNode is None.

    A tree node is left-heavy when its balance factor is larger than 0  (bf > 0).
    A tree node is right-heavy when its balance factor is smaller than 0 (bf < 0).
    """
    p_node = p_node_ptr.ptr
    assert p_node

    # calculate its balance factor
    b_factor = bitree_balance_factor(p_node)

    if b_factor > 1 and bitree_balance_factor(p_node.left_child) >= 0:
        # Left-Left Case:  the unbalanced node is left-heavy, and its left child is left-heavy or in-balance
        #
        #                  Suppose NodeC has a right child, NodeD.
        #                  When NodeD is deleted from the AVL Tree, NodeC becomes unbalanced.
        #                  But NodeC's left child (NodeA) can be in-balance when NodeB exists.
        #
        #             *pNodePtr
        #                 .
        #                 .
        #                 .
        #                 V
        #               NodeC  (unbalanced node)
        #                /
        #             NodeA
        #             /   \
        #         Node0   NodeB (or None)
        print("Left-Left Case: Right Rotate")
        bitree_right_rotate(p_node_ptr)
    elif b_factor < -1 and bitree_balance_factor(p_node.right_child) <= 0:
        # Right-Right Case: the unbalanced node is right-heavy, and its right child is right-heavy or in-balance
        #
        #         *pNodePtr
        #             .
        #             .
        #             .
        #             V
        #           NodeA  (unbalanced node)
        #              \
        #             NodeC
        #             /   \
        #         NodeB   Node0
        #       (or None)
        print("Right-Right Case: Left Rotate")
        bitree_left_rotate(p_node_ptr)
    elif b_factor > 1 and bitree_balance_factor(p_node.left_child) < 0:
        # Left-Right Case:  the unbalanced node is left-heavy, and its left child is right-heavy
        #
        #             *pNodePtr
        #                 .
        #                 .
        #                 .
        #                 V
        #               NodeC   (unbalanced)
        #                /
        #             NodeA
        #                \
        #               NodeB
        print("Left-Right Case: Left Rotate + Right Rotate")
        bitree_left_rotate(NodePtrRef(p_node, "left_child"))
        p_cnt.value += 1
        gen_one_image(p_root.ptr, graph_name, file_name, p_cnt.value)
        bitree_right_rotate(p_node_ptr)
    elif b_factor < -1 and bitree_balance_factor(p_node.right_child) > 0:
        # Right-Left Case:  the unbalanced node is right-heavy, and its right child is left-heavy
        #
        #             *pNodePtr
        #                 .
        #                 .
        #                 .
        #                 V
        #               NodeA  (unbalanced)
        #                  \
        #                 NodeC
        #                 /
        #             NodeB
        print("Right-Left Case: Right Rotate + Left Rotate")
        bitree_right_rotate(NodePtrRef(p_node, "right_child"))
        p_cnt.value += 1
        gen_one_image(p_root.ptr, graph_name, file_name, p_cnt.value)
        bitree_left_rotate(p_node_ptr)


def bitree_insert(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int,
                  node_name: Optional[str], p_cnt: Counter) -> None:
    p_node = p_node_ptr.ptr
    assert p_cnt
    graph_name = "BiTreeBiTreeInsert"
    file_name = "images/BiTreeBiTreeInsert"
    if p_node is None:
        tmp = create_binary_tree_node(num_val, node_name, None, None)
        p_node_ptr.ptr = tmp
        print(f"inserting {num_val}")
        return
    else:
        # on stack
        p_node.visited = 1
        if num_val < p_node.value.num_val:
            bitree_insert(p_root, NodePtrRef(p_node, "left_child"), num_val, node_name, p_cnt)
        elif num_val > p_node.value.num_val:
            bitree_insert(p_root, NodePtrRef(p_node, "right_child"), num_val, node_name, p_cnt)
        else:
            # If num_val is already in the binary search tree, do nothing.
            # off stack
            p_node.visited = 0
            return

        # recalculate and store its height
        p_node.height = 1 + get_max(bitree_height(p_node.left_child), bitree_height(p_node.right_child))

        p_cnt.value += 1
        gen_one_image(p_root.ptr, graph_name, file_name, p_cnt.value)

        _bitree_self_balance(p_root, p_node_ptr, p_cnt, graph_name, file_name)
        # off stack
        p_node.visited = 0


# Like '#if 0' in the C code, this exercise is disabled (the blanks are not valid Python).
#
# def bitree_search(root: BiTreeNodePtr, num_val: int) -> BiTreeNodePtr:
#     if ______Q1______:
#         return ______Q2______
#     elif num_val == root.value.num_val:
#         return ______Q3______
#     elif num_val < root.value.num_val:
#         return ______Q4______
#     else:  # num_val > root.value.num_val
#         return ______Q5______


def bitree_min_value_node(root: BiTreeNodePtr) -> BiTreeNodePtr:
    cur = root
    # Get the left-most node
    while cur is not None and cur.left_child is not None:
        cur = cur.left_child
    return cur


def bitree_delete(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int, p_cnt: Counter) -> None:
    """
    The parameter p_root is only used for generating the image of the binary search tree.
    In this recursive function, *pNodePtr might point to a sub-tree in the BST.
    """
    assert p_cnt
    graph_name = "BiTreeDelete"
    file_name = "images/BiTreeDelete"
    p_node = p_node_ptr.ptr
    if p_node:
        # It is on stack
        p_node.visited = 1
        if num_val < p_node.value.num_val:
            bitree_delete(p_root, NodePtrRef(p_node, "left_child"), num_val, p_cnt)
        elif num_val > p_node.value.num_val:
            bitree_delete(p_root, NodePtrRef(p_node, "right_child"), num_val, p_cnt)
        else:
            # If the node (to be deleted) has:
            #
            #     0 child:
            #
            #         left_child == None && right_child == None    // case 00
            #
            #     1 child:
            #
            #         left_child == None && right_child != None    // case 01
            #
            #         or
            #         left_child != None && right_child == None    // case 10
            #
            #     2 children:
            #
            #         left_child != None && right_child != None    // case 11
            if p_node.left_child is None:  # case 00 and case 01
                tmp = p_node.right_child
                print(f"deleting {p_node.value.num_val}")
                # free(pNode) in C
                p_node_ptr.ptr = tmp
            elif p_node.right_child is None:  # case 10
                tmp = p_node.left_child
                print(f"deleting {p_node.value.num_val}")
                # free(pNode) in C
                p_node_ptr.ptr = tmp
            else:
                # case 11:  with two children
                # Get p_node's in-order successor, which is left-most node in its right sub-tree.
                p_successor = bitree_min_value_node(p_node.right_child)

                # (Swapping is done for clearer debugging output)
                # Swap the values of the node pointed to by p_node and its in-order successor
                p_node.value, p_successor.value = p_successor.value, p_node.value

                # Display the inconsistent state
                p_cnt.value += 1
                gen_one_image(p_root.ptr, graph_name, file_name, p_cnt.value)

                # Now, num_val is in right sub-tree. Let us recursively delete it.
                # Temporarily, the whole binary search tree is at an inconsistent state.
                # It will become consistent when the deletion is really done.
                bitree_delete(p_root, NodePtrRef(p_node, "right_child"), p_successor.value.num_val, p_cnt)
        #
        p_node = p_node_ptr.ptr
        # If it is None, just return.
        if p_node is None:
            return

        # recalculate and store its height
        p_node.height = 1 + get_max(bitree_height(p_node.left_child), bitree_height(p_node.right_child))
        p_cnt.value += 1
        gen_one_image(p_root.ptr, graph_name, file_name, p_cnt.value)

        _bitree_self_balance(p_root, p_node_ptr, p_cnt, graph_name, file_name)
        # It is not on stack
        p_node.visited = 0
