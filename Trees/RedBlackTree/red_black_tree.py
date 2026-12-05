"""
    Red-black tree (without a parent field); Python port of RedBlackTree.h / RedBlackTree.c.

    About pointers to pointers (RBTreeNodePtr *pNodePtr in C)
    ---------------------------------------------------------
    The C functions receive the ADDRESS of a pointer (e.g., &root or &pNode->left),
    so that they can make that pointer refer to another node (e.g., after a rotation).
    Python has no '&', so we emulate such an address with a NodePtrRef object, which
    remembers WHERE the pointer is stored (an object and the name of its field):

        C:       RBTreeNodePtr *pNodePtr = &pNode->left;      *pNodePtr = pNodeA;
        Python:  p_node_ptr = NodePtrRef(p_node, "left");     p_node_ptr.ptr = p_node_a

    Likewise, 'long *pCnt' is emulated with a Counter object (p_cnt.value).
"""
from __future__ import annotations
import sys
from enum import IntEnum
from typing import Any, Callable, Optional

sys.setrecursionlimit(100000)

# Max length of an identifier (e.g., the name for a tree node)
MAX_ID_LEN = 127


class NodeValue:
    __slots__ = ("num_val",)

    def __init__(self, num_val: int = 0) -> None:
        # e.g, "9000", "Node A", "Node B"
        # name: str
        # value of an integer, e.g., 2024
        self.num_val = num_val


class NodeColor(IntEnum):
    RED = 0
    BLACK = 1


RED = NodeColor.RED
BLACK = NodeColor.BLACK


class RBTreeNode:
    __slots__ = ("left", "right", "color", "value", "black_height", "visited")

    def __init__(self) -> None:
        # left subtree
        self.left: Optional[RBTreeNode] = None
        # right subtree
        self.right: Optional[RBTreeNode] = None
        # red or black
        self.color = RED
        # The value of a binary tree node:
        self.value = NodeValue()

        # For testing and algorithm visualization
        # Speed up CheckRBTree()
        self.black_height = 0
        # whether this node has been visited
        self.visited = 0


RBTreeNodePtr = Optional[RBTreeNode]
NodeVisitor = Callable[[RBTreeNode], None]


class _Box:
    """A standalone pointer variable (e.g., 'RBTreeNodePtr root = NULL;' in C)."""
    __slots__ = ("_value",)

    def __init__(self) -> None:
        self._value: RBTreeNodePtr = None


class NodePtrRef:
    """
    Emulates 'RBTreeNodePtr *' (the address of an RBTreeNodePtr variable or field).

    NodePtrRef(node, "left")  ~  &node->left
    NodePtrRef()              ~  &root   (a standalone pointer variable, initially NULL)
    """
    __slots__ = ("owner", "field")

    def __init__(self, owner: Any = None, field: str = "_value") -> None:
        if owner is None:
            owner = _Box()
        self.owner = owner
        self.field = field

    @property
    def ptr(self) -> RBTreeNodePtr:
        # *pNodePtr
        return getattr(self.owner, self.field)

    @ptr.setter
    def ptr(self, node: RBTreeNodePtr) -> None:
        # *pNodePtr = node
        setattr(self.owner, self.field, node)


class Counter:
    """Emulates 'long *pCnt' (a counter shared by reference)."""
    __slots__ = ("value",)

    def __init__(self, value: int = 0) -> None:
        self.value = value


class DoubleBlackState(IntEnum):
    # no violation in deletion or fixed
    NO_DOUBLE_BACK = 0
    # violation in deletion generated
    DOUBLE_BLACK_GENERATED = 1
    # violation in deletion propagated from its left child
    DOUBLE_BLACK_FROM_LEFT = 2
    # violation in deletion propagated from its right child
    DOUBLE_BLACK_FROM_RIGHT = 3


NO_DOUBLE_BACK = DoubleBlackState.NO_DOUBLE_BACK
DOUBLE_BLACK_FROM_LEFT = DoubleBlackState.DOUBLE_BLACK_FROM_LEFT
DOUBLE_BLACK_FROM_RIGHT = DoubleBlackState.DOUBLE_BLACK_FROM_RIGHT


class TraversalDirection(IntEnum):
    # the node being visited is a left node
    TURN_LEFT = 2
    # the node being visited is a right node
    TURN_RIGHT = 3


TURN_LEFT = TraversalDirection.TURN_LEFT
TURN_RIGHT = TraversalDirection.TURN_RIGHT

# whether to generate intermediate images in inserting or deleting nodes
ENABLE_GEN_INTERMEDIATE_IMAGES = True

ILLEGAL_TREE_HEIGHT = -1


class RBTreeNodeState(IntEnum):
    """
    The cases in fix_violations_in_insertion():

    e.g., RedParentRedUncle_RXXX represents

                Grandparent
                 /     \\
                /       \\
        Red Parent     Red Uncle
            /
           /
        Red Child (inserted)
    """
    # R + R
    RedParentRedUncle_RXXX = 0  # red parent, red uncle, left red child
    RedParentRedUncle_XRXX = 1  # red parent, red uncle, right red child
    RedUncleRedParent_XXRX = 2  # red uncle, red parent, left red child
    RedUncleRedParent_XXXR = 3  # red uncle, red parent, right red child
    # R + B
    RedParentBlackUncle_RXXX = 4  # red parent, black uncle, left red child
    RedParentBlackUncle_XRXX = 5  # red parent, black uncle, right red child
    BlackUncleRedParent_XXRX = 6  # black uncle, red parent, left red child
    BlackUncleRedParent_XXXR = 7  # black uncle, red parent, right red child
    # other: e.g., B + B
    OtherRBState = 8


S = RBTreeNodeState

_has_intermediate_images = 0


def set_intermediate_images(enable_state: int) -> None:
    global _has_intermediate_images
    _has_intermediate_images = enable_state


def _gen_one_image(p_root: NodePtrRef, graph_name: str, file_name: str, p_cnt: Counter,
                   comment: str, node_key: int) -> None:
    """The GEN_ONE_IMAGE(comment, nodeKey) macro in the C code."""
    if ENABLE_GEN_INTERMEDIATE_IMAGES and _has_intermediate_images:
        # imported here to avoid a circular import (rbtree2dot imports this module)
        from rbtree2dot import rb_tree_gen_one_image
        p_cnt.value += 1
        rb_tree_gen_one_image(p_root.ptr, graph_name, file_name, p_cnt.value, comment, node_key)


def _set_tree_node_color(p_node: RBTreeNode, color: NodeColor) -> None:
    p_node.color = color


def has_red_left(p_node: RBTreeNode) -> bool:
    return p_node.left is not None and p_node.left.color == RED


def has_black_left(p_node: RBTreeNode) -> bool:
    return (not p_node.left) or (p_node.left.color == BLACK)


def has_red_right(p_node: RBTreeNode) -> bool:
    return p_node.right is not None and p_node.right.color == RED


def has_black_right(p_node: RBTreeNode) -> bool:
    return (not p_node.right) or (p_node.right.color == BLACK)


def _get_rb_tree_node_state(p_node: RBTreeNode) -> RBTreeNodeState:
    assert p_node

    if has_red_left(p_node) and has_red_right(p_node):
        if has_red_left(p_node.left):
            return S.RedParentRedUncle_RXXX
        elif has_red_right(p_node.left):
            return S.RedParentRedUncle_XRXX
        elif has_red_left(p_node.right):
            return S.RedUncleRedParent_XXRX
        elif has_red_right(p_node.right):
            return S.RedUncleRedParent_XXXR
    elif has_red_left(p_node) and has_black_right(p_node):
        if has_red_left(p_node.left):
            return S.RedParentBlackUncle_RXXX
        elif has_red_right(p_node.left):
            return S.RedParentBlackUncle_XRXX
    elif has_black_left(p_node) and has_red_right(p_node):
        if has_red_left(p_node.right):
            return S.BlackUncleRedParent_XXRX
        elif has_red_right(p_node.right):
            return S.BlackUncleRedParent_XXXR
    return S.OtherRBState


# ################################# Red-Black Tree #########################################

def rb_tree_reset_black_height(p_node: RBTreeNodePtr) -> None:
    if p_node:
        p_node.black_height = ILLEGAL_TREE_HEIGHT
        rb_tree_reset_black_height(p_node.left)
        rb_tree_reset_black_height(p_node.right)


def rb_tree_black_height(p_node: RBTreeNodePtr) -> int:
    if p_node:
        if p_node.black_height != ILLEGAL_TREE_HEIGHT:
            return p_node.black_height
        left_len = rb_tree_black_height(p_node.left)
        right_len = rb_tree_black_height(p_node.right)
        assert left_len == right_len
        if p_node.color == BLACK:
            p_node.black_height = 1 + left_len
            return 1 + left_len
        else:
            p_node.black_height = left_len
            return left_len
    else:
        return 0


def rb_tree_get_real_height(p_node: RBTreeNodePtr) -> int:
    """Ignore node color"""
    if p_node:
        left_len = rb_tree_get_real_height(p_node.left)
        right_len = rb_tree_get_real_height(p_node.right)
        return (left_len + 1) if left_len > right_len else (right_len + 1)
    else:
        return 0


def _create_rb_tree_node(num_val: int, node_name: Optional[str],
                         left: RBTreeNodePtr, right: RBTreeNodePtr) -> RBTreeNode:
    p_node = RBTreeNode()
    p_node.value.num_val = num_val
    p_node.left = left
    p_node.right = right
    p_node.visited = 0
    p_node.black_height = ILLEGAL_TREE_HEIGHT
    _set_tree_node_color(p_node, RED)
    return p_node


def create_rb_tree() -> RBTreeNodePtr:
    return None


def release_rb_tree(root: RBTreeNodePtr) -> None:
    # In C, this frees every node. Python's garbage collector does it for us.
    if root:
        release_rb_tree(root.left)
        release_rb_tree(root.right)
        root.left = root.right = None


def in_order_traversal(root: RBTreeNodePtr, visit: NodeVisitor) -> None:
    if root:
        in_order_traversal(root.left, visit)
        visit(root)
        in_order_traversal(root.right, visit)


def _rb_tree_right_rotate(p_node_ptr: NodePtrRef) -> None:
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
    p_node_a = p_node_c.left
    p_node_b = p_node_a.right

    p_node_a.right = p_node_c
    p_node_c.left = p_node_b
    p_node_ptr.ptr = p_node_a


def _rb_tree_left_rotate(p_node_ptr: NodePtrRef) -> None:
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
    p_node_c = p_node_a.right
    p_node_b = p_node_c.left

    p_node_c.left = p_node_a
    p_node_a.right = p_node_b
    p_node_ptr.ptr = p_node_c


# ######################################## RBTreeInsert() ############################################

def _fix_violations_in_insertion(p_root: NodePtrRef, p_node_ptr: NodePtrRef,
                                 p_cnt: Counter, graph_name: str, file_name: str) -> None:
    """
    The unbalance might be propagated upward.
    """
    p_node = p_node_ptr.ptr
    assert p_node

    def gen_one_image(comment: str, node_key: int) -> None:
        _gen_one_image(p_root, graph_name, file_name, p_cnt, comment, node_key)

    state = _get_rb_tree_node_state(p_node)
    if state == S.OtherRBState:
        return
    # gen_one_image("Before FixViolationsInInsertion()", p_node_ptr.ptr.value.num_val)
    if state in (S.RedParentRedUncle_RXXX, S.RedParentRedUncle_XRXX,
                 S.RedUncleRedParent_XXRX, S.RedUncleRedParent_XXXR):
        gen_one_image("red uncle + black grandparent:\n"
                      "after coloring, propagate it upwards to",
                      p_node.value.num_val)
        # RedParentRedUncle_RXXX:
        # (Other three cases omitted)
        #
        # -----------------------------------------------------------------------
        #         Initial                        After recoloring
        # -----------------------------------------------------------------------
        #
        #      (*pNodePtr)                         (*pNodePtr)
        #          |                                   |
        #          |                                   |
        #          V                                   V
        #         Node (B)                         Node (R)
        #       /      \                            /      \
        #      /        \                          /        \
        #  Red Parent    Red Uncle         Red Parent (B)    Red Uncle (B)
        #    /                                   /
        #   /                                   /
        # Red Child (inserted)            Red Child
        #
        # -----------------------------------------------------------------------
        _set_tree_node_color(p_node, RED)
        _set_tree_node_color(p_node.left, BLACK)
        _set_tree_node_color(p_node.right, BLACK)
    elif state == S.RedParentBlackUncle_RXXX:
        gen_one_image("black right uncle + black grandparent:\n"
                      "right rotation and coloring, to fix the red-red violation at the RXXX grandchild of",
                      p_node.value.num_val)
        # -----------------------------------------------------------------------
        #       Initial                   After right rotation and recoloring
        # -----------------------------------------------------------------------
        #
        #      (*pNodePtr)                         (*pNodePtr)
        #          |                                   |
        #          |                                   |
        #          V                                   V
        #        Node (B)                          Red Parent (B)
        #       /      \                            /      \
        #      /        \                          /        \
        # Red Parent   Black Uncle         Red Child      Node (R)
        #    /         (null)                                  \
        #   /                                                   \
        # Red Child                                        Black Uncle (null)
        # (inserted)
        # -----------------------------------------------------------------------
        _rb_tree_right_rotate(p_node_ptr)

        _set_tree_node_color(p_node_ptr.ptr, BLACK)
        _set_tree_node_color(p_node_ptr.ptr.right, RED)
    elif state == S.RedParentBlackUncle_XRXX:
        gen_one_image("black right uncle + black grandparent:\n"
                      "LR rotations and coloring, to fix the red-red violation at the XRXX grandchild of",
                      p_node.value.num_val)
        # ------------------------------------------------------------------------------------------------------
        #       Initial                      After left rotation         After right rotation and recoloring
        # ------------------------------------------------------------------------------------------------------
        #
        #      (*pNodePtr)                        (*pNodePtr)                      (*pNodePtr)
        #          |                                  |                                |
        #          |                                  |                                |
        #          V                                  V                                V
        #        Node (B)                           Node (B)                       Red Child (B)
        #       /      \                           /      \                         /      \
        #      /        \                         /        \                       /        \
        # Red Parent   Black Uncle           Red Child   Black Uncle      Red Parent      Node (R)
        #      \       (null)                   /         (null)                               \
        #       \                              /                                                \
        #       Red Child                 Red Parent                                     Black Uncle (null)
        #       (inserted)
        # ------------------------------------------------------------------------------------------------------
        _rb_tree_left_rotate(NodePtrRef(p_node, "left"))
        gen_one_image("After left rotation", p_node.left.value.num_val)

        _rb_tree_right_rotate(p_node_ptr)

        _set_tree_node_color(p_node_ptr.ptr, BLACK)
        _set_tree_node_color(p_node_ptr.ptr.right, RED)
    elif state == S.BlackUncleRedParent_XXRX:
        gen_one_image("black left uncle + black grandparent:\n"
                      "RL rotations and coloring, to fix the red-red violation at the XXRX grandchild of",
                      p_node.value.num_val)
        # ------------------------------------------------------------------------------------------------------
        #       Initial                       After right rotation          After left rotation and recoloring
        # ------------------------------------------------------------------------------------------------------
        #
        #      (*pNodePtr)                        (*pNodePtr)                      (*pNodePtr)
        #          |                                  |                                |
        #          |                                  |                                |
        #          V                                  V                                V
        #         Node (B)                           Node (B)                        Red Child (B)
        #       /      \                           /      \                          /      \
        #      /        \                         /        \                        /        \
        # Black Uncle   Red Parent           Black Uncle   Red Child             Node (R)    Red Parent
        #  (null)       /                      (null)        \                    /
        #              /                                      \                  /
        #          Red Child                                Red Parent      Black Uncle
        #          (inserted)                                                  (null)
        # ------------------------------------------------------------------------------------------------------
        _rb_tree_right_rotate(NodePtrRef(p_node, "right"))
        gen_one_image("After right rotation", p_node.right.value.num_val)

        _rb_tree_left_rotate(p_node_ptr)

        _set_tree_node_color(p_node_ptr.ptr, BLACK)
        _set_tree_node_color(p_node_ptr.ptr.left, RED)
    elif state == S.BlackUncleRedParent_XXXR:
        gen_one_image("black left uncle + black grandparent:\n"
                      "left rotation and coloring, to fix the red-red violation at the XXXR grandchild of",
                      p_node.value.num_val)
        # -----------------------------------------------------------------------
        #       Initial                    After left rotation and recoloring
        # -----------------------------------------------------------------------
        #
        #      (*pNodePtr)                         (*pNodePtr)
        #          |                                   |
        #          |                                   |
        #          V                                   V
        #        Node (B)                          Red Parent (B)
        #       /      \                            /      \
        #      /        \                          /        \
        # Black Uncle   Red Parent           Node (R)      Red Child
        #   (null)         \                      /
        #                   \                    /
        #                Red Child         Black Uncle (null)
        #                (inserted)
        # -----------------------------------------------------------------------
        _rb_tree_left_rotate(p_node_ptr)

        _set_tree_node_color(p_node_ptr.ptr, BLACK)
        _set_tree_node_color(p_node_ptr.ptr.left, RED)
    gen_one_image("After fixing the red-red violation at the grandchild of", p_node.value.num_val)


def _recursive_rb_tree_insert(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int,
                              node_name: Optional[str], p_cnt: Counter) -> None:
    p_node = p_node_ptr.ptr
    assert p_cnt

    graph_name = "RBTree"
    file_name = "images/RBTree1Insert"

    if p_node is None:
        tmp = _create_rb_tree_node(num_val, node_name, None, None)
        p_node_ptr.ptr = tmp
        # print(f"inserting {num_val}")
        return
    else:
        # on stack
        p_node.visited = 1
        if num_val < p_node.value.num_val:
            _recursive_rb_tree_insert(p_root, NodePtrRef(p_node, "left"), num_val, node_name, p_cnt)
        elif num_val > p_node.value.num_val:
            _recursive_rb_tree_insert(p_root, NodePtrRef(p_node, "right"), num_val, node_name, p_cnt)
        else:
            # If num_val is already in the binary search tree, do nothing.
            # off stack
            p_node.visited = 0
            return
        # The inserted node is RED node. We will update black heights in fix_violations_in_insertion().
        _fix_violations_in_insertion(p_root, p_node_ptr, p_cnt, graph_name, file_name)
        # off stack
        p_node.visited = 0


def rb_tree_insert(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int,
                   node_name: Optional[str], p_cnt: Counter) -> None:
    _recursive_rb_tree_insert(p_root, p_node_ptr, num_val, node_name, p_cnt)
    p_node = p_node_ptr.ptr
    p_node.color = BLACK


# ######################################## RBTreeDelete() ############################################

def _bitree_max_value_node(root: RBTreeNodePtr) -> RBTreeNodePtr:
    cur = root
    # Get the right-most node
    while cur is not None and cur.right is not None:
        cur = cur.right
    return cur


def _fix_red_right_sibling_in_deletion(p_root: NodePtrRef, p_node_ptr: NodePtrRef,
                                       graph_name: str, file_name: str, p_cnt: Counter) -> int:
    """
    The unbalance can be fixed in this function.
    """
    p_node = p_node_ptr.ptr
    _gen_one_image(p_root, graph_name, file_name, p_cnt,
                   "red right sibling + black parent:\n"
                   "left rotation and coloring, to convert it into a black-sibling-red-parent violation",
                   p_node.value.num_val)
    # sibling will become a black grandparent
    _set_tree_node_color(p_node.right, BLACK)
    _set_tree_node_color(p_node, RED)
    #
    # -----------------------------------------------------------------------
    #           Initial                      After left rotation + coloring
    # -----------------------------------------------------------------------
    #
    #           (*pNodePtr)                              (*pNodePtr)
    #               |                                        |
    #               |                                        |
    #               V                                        V
    #           Node (B)                                Sibling (B)
    #           /      \                                 /        \
    #          /        \                               /          \
    # Deleted (B)     Sibling (R)                  Node (R)      Black2
    #                  /      \                    /     \
    #                 /        \                  /       \
    #             Black1       Black2       Deleted (B)    Black1
    #
    # =======================================================================
    # Black1 and Black2 may have 0, 1, or 2 red children.
    #
    # The red-black tree needs to be rebalanced later.
    # -----------------------------------------------------------------------
    _rb_tree_left_rotate(p_node_ptr)
    _gen_one_image(p_root, graph_name, file_name, p_cnt,
                   "After left rotation and coloring,\n"
                   "a black-sibling-red-parent violation at the left child of",
                   p_node.value.num_val)

    return _fix_black_right_sibling_in_deletion(p_root, NodePtrRef(p_node_ptr.ptr, "left"),
                                                graph_name, file_name, p_cnt)


def _fix_red_left_sibling_in_deletion(p_root: NodePtrRef, p_node_ptr: NodePtrRef,
                                      graph_name: str, file_name: str, p_cnt: Counter) -> int:
    """
    The unbalance can be fixed in this function.
    """
    p_node = p_node_ptr.ptr
    _gen_one_image(p_root, graph_name, file_name, p_cnt,
                   "red left sibling + black parent:\n"
                   "right rotation and coloring, to convert it into a black-sibling-red-parent violation",
                   p_node.value.num_val)
    # sibling will become a black grandparent
    _set_tree_node_color(p_node.left, BLACK)
    _set_tree_node_color(p_node, RED)
    # -----------------------------------------------------------------------
    #              Initial               After right rotation and recoloring
    # -----------------------------------------------------------------------
    #
    #              (*pNodePtr)                         (*pNodePtr)
    #                  |                                   |
    #                  |                                   |
    #                  V                                   V
    #               Node (B)                           Sibling (B)
    #               /      \                           /     \
    #              /        \                         /       \
    #      Sibling (R)     Deleted (B)             Black1    Node (R)
    #         /      \                                       /   \
    #        /        \                                     /     \
    #    Black1       Black2                            Black2     Deleted (B)
    #
    # =======================================================================
    # Black1 and Black2 may have 0, 1, or 2 red children.
    #
    # The red-black tree needs to be rebalanced later.
    # -----------------------------------------------------------------------
    _rb_tree_right_rotate(p_node_ptr)
    _gen_one_image(p_root, graph_name, file_name, p_cnt,
                   "After right rotation and coloring,\n"
                   "a black-sibling-red-parent violation at the right child of",
                   p_node.value.num_val)
    return _fix_black_left_sibling_in_deletion(p_root, NodePtrRef(p_node_ptr.ptr, "right"),
                                               graph_name, file_name, p_cnt)


def _fix_black_right_sibling_in_deletion(p_root: NodePtrRef, p_node_ptr: NodePtrRef,
                                         graph_name: str, file_name: str, p_cnt: Counter) -> int:
    """
    The unbalance might be propagated upward.
    """
    p_node = p_node_ptr.ptr

    def gen_one_image(comment: str, node_key: int) -> None:
        _gen_one_image(p_root, graph_name, file_name, p_cnt, comment, node_key)

    if has_black_left(p_node.right) and has_black_right(p_node.right):
        if p_node.color == RED:
            gen_one_image("black right sibling + two black nephews + red parent:\n"
                          "coloring, to fix double black at the left child of ", p_node.value.num_val)
        else:
            gen_one_image("black right sibling + two black nephews + black parent:\n"
                          "after coloring, propagate the double black upwards from the left child of",
                          p_node.value.num_val)
        # Case 1:  black right sibling + two black nephews
        #
        # -----------------------------------------------------------------------
        #         Initial                         After recoloring
        # -----------------------------------------------------------------------
        #
        #        (*pNodePtr)                       (*pNodePtr)
        #            |                                 |
        #            |                                 |
        #            v                                 v
        #           Node                             Node (B)
        #         /      \                          /      \
        #        /        \                        /        \
        # Deleted (B)    Sibling (B)        Deleted (B)    Sibling (R)
        #                 /  \                              /  \
        #                /    \                            /    \
        #              null    null                      null    null
        # -----------------------------------------------------------------------
        #
        # We propagate the 'double black' (i.e., Deleted (B)) upwards if 'Node' was BLACK before recoloring.
        # But if 'Node' was RED, then the red-black tree is balanced after recoloring.
        fixed = 0
        if p_node.color == RED:
            fixed = 1
        _set_tree_node_color(p_node.right, RED)
        _set_tree_node_color(p_node, BLACK)

        return fixed
    elif has_red_right(p_node.right):
        gen_one_image("black right sibling + red right nephew:\n"
                      "left rotation and coloring, to fix the double black at the left child of",
                      p_node.value.num_val)
        root_color = p_node.color
        # Case 2: black right sibling + red right nephew (Red2)
        #
        # -----------------------------------------------------------------------
        #          Initial                After left rotation and recoloring
        # -----------------------------------------------------------------------
        #
        #        (*pNodePtr)                       (*pNodePtr)
        #            |                                 |
        #            |                                 |
        #            v                                 v
        #         Node (rootColor)                   Sibling (rootColor)
        #         /      \                          /      \
        #        /        \                        /        \
        # Deleted (B)    Sibling (B)           Node (B)    Red2 (B)
        #                    \                   /
        #                     \                 /
        #                     Red2           Deleted (B)
        # -----------------------------------------------------------------------
        _rb_tree_left_rotate(p_node_ptr)

        _set_tree_node_color(p_node, BLACK)
        _set_tree_node_color(p_node_ptr.ptr.right, BLACK)
        _set_tree_node_color(p_node_ptr.ptr, root_color)
    elif has_red_left(p_node.right):
        gen_one_image("black right sibling + red left nephew:\n"
                      "RL rotations and coloring, to fix the double black at the left child of",
                      p_node.value.num_val)
        root_color = p_node.color
        # Case 3: black right sibling + red left nephew (Red1), but no red right nephew (Red2)
        #
        # ---------------------------------------------------------------------------------------------------------------
        #          Initial                     After right rotation              After left rotation and  recoloring
        # ---------------------------------------------------------------------------------------------------------------
        #
        #        (*pNodePtr)                       (*pNodePtr)                          (*pNodePtr)
        #            |                                 |                                    |
        #            |                                 |                                    |
        #            v                                 v                                    v
        #         Node (rootColor)                   Node (rootColor)                     Red1 (rootColor)
        #         /      \                          /      \                             /      \
        #        /        \                        /        \                           /        \
        # Deleted (B)    Sibling (B)         Deleted (B)    Red1                  Node (B)    Sibling (B)
        #                 /  \                                 \                      /
        #                /    \                                 \                    /
        #              Red1   null                             Sibling (B)      Deleted (B)
        # ---------------------------------------------------------------------------------------------------------------
        _rb_tree_right_rotate(NodePtrRef(p_node_ptr.ptr, "right"))

        gen_one_image("After right rotation", p_node_ptr.ptr.right.value.num_val)

        _rb_tree_left_rotate(p_node_ptr)

        _set_tree_node_color(p_node, BLACK)
        _set_tree_node_color(p_node_ptr.ptr, root_color)
    return 1


def _fix_black_left_sibling_in_deletion(p_root: NodePtrRef, p_node_ptr: NodePtrRef,
                                        graph_name: str, file_name: str, p_cnt: Counter) -> int:
    """
    The unbalance might be propagated upward.
    """
    p_node = p_node_ptr.ptr
    root_color = p_node.color

    def gen_one_image(comment: str, node_key: int) -> None:
        _gen_one_image(p_root, graph_name, file_name, p_cnt, comment, node_key)

    if has_black_left(p_node.left) and has_black_right(p_node.left):
        if p_node.color == RED:
            gen_one_image("black left sibling + two black nephews + red parent:\n "
                          "coloring, to fix the double black at the right child of", p_node.value.num_val)
        else:
            gen_one_image("black left sibling + two black nephews + black parent:\n"
                          "after coloring, propagate the double black upwards from the right child of",
                          p_node.value.num_val)
        # Case 1:  black left sibling + two black nephews
        #
        # -----------------------------------------------------------------------
        #           Initial                        After recoloring
        # -----------------------------------------------------------------------
        #
        #        (*pNodePtr)                         (*pNodePtr)
        #            |                                   |
        #            |                                   |
        #            v                                   v
        #           Node                                Node (B)
        #         /      \                            /      \
        #        /        \                          /        \
        # Sibling (B)    Deleted (B)          Sibling (R)    Deleted (B)
        #     /  \                                /  \
        #    /    \                              /    \
        #  null    null                        null    null
        # -----------------------------------------------------------------------
        #
        # We propagate the 'double black' (i.e., Deleted (B)) upwards if 'Node' was BLACK before recoloring.
        # But if 'Node' was RED, then the red-black tree is balanced after recoloring.
        fixed = 0
        if p_node.color == RED:
            fixed = 1
        _set_tree_node_color(p_node.left, RED)
        _set_tree_node_color(p_node, BLACK)
        return fixed
    elif has_red_right(p_node.left):
        gen_one_image("black left sibling + red right nephew:\n"
                      "LR rotations and coloring, to fix the double black at the right child of",
                      p_node.value.num_val)
        # Case 2: black left sibling + red right nephew (Red2)
        #
        # ---------------------------------------------------------------------------------------------------------------
        #           Initial                       After left rotation              After right rotation and  recoloring
        # ---------------------------------------------------------------------------------------------------------------
        #
        #        (*pNodePtr)                        (*pNodePtr)                      (*pNodePtr)
        #            |                                  |                                |
        #            |                                  |                                |
        #            v                                  v                                v
        #       Node (rootColor)                    Node (rootColor)                   Red2 (rootColor)
        #         /      \                           /      \                         /      \
        #        /        \                         /        \                       /        \
        # Sibling (B)    Deleted (B)             Red2       Deleted (B)        Sibling (B)    Node (B)
        #     /  \                               /                                               \
        #    /    \                             /                                                 \
        #         Red2                   Sibling (B)                                              Deleted (B)
        # ---------------------------------------------------------------------------------------------------------------
        _rb_tree_left_rotate(NodePtrRef(p_node_ptr.ptr, "left"))
        gen_one_image("After left rotation", p_node_ptr.ptr.left.value.num_val)

        _rb_tree_right_rotate(p_node_ptr)

        _set_tree_node_color(p_node, BLACK)
        _set_tree_node_color(p_node_ptr.ptr, root_color)
    elif has_red_left(p_node.left):
        gen_one_image("black left sibling + red left nephew:\n"
                      "right rotation and coloring, to fix the double black at the right child of",
                      p_node.value.num_val)
        # Case 3: black left sibling + red left nephew (Red1), but no red right nephew (Red2)
        #
        # -----------------------------------------------------------------------
        #           Initial                 After right rotation and recoloring
        # -----------------------------------------------------------------------
        #
        #        (*pNodePtr)                         (*pNodePtr)
        #            |                                   |
        #            |                                   |
        #            v                                   v
        #          Node (rootColor)                  Sibling (rootColor)
        #         /      \                            /      \
        #        /        \                          /        \
        # Sibling (B)    Deleted (B)            Red1 (B)    Node (B)
        #     /  \                                              \
        #    /    \                                              \
        # Red1    null                                          Deleted (B)
        # -----------------------------------------------------------------------
        _rb_tree_right_rotate(p_node_ptr)

        _set_tree_node_color(p_node_ptr.ptr.left, BLACK)
        _set_tree_node_color(p_node, BLACK)
        _set_tree_node_color(p_node_ptr.ptr, root_color)
    return 1


def _recursive_rb_tree_delete(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int,
                              p_cnt: Counter, direction: TraversalDirection) -> DoubleBlackState:
    """
    The parameter p_root is only used for generating the image of the binary search tree.
    In this recursive function, *pNodePtr might point to a sub-tree in the BST.
    """
    assert p_cnt
    graph_name = "RBTree"
    file_name = "images/RBTree2Delete"
    p_node = p_node_ptr.ptr

    def gen_one_image(comment: str, node_key: int) -> None:
        _gen_one_image(p_root, graph_name, file_name, p_cnt, comment, node_key)

    db_state = NO_DOUBLE_BACK

    if p_node:
        # It is on stack
        p_node.visited = 1

        if num_val < p_node.value.num_val:
            db_state = _recursive_rb_tree_delete(p_root, NodePtrRef(p_node, "left"), num_val, p_cnt, TURN_LEFT)
        elif num_val > p_node.value.num_val:
            db_state = _recursive_rb_tree_delete(p_root, NodePtrRef(p_node, "right"), num_val, p_cnt, TURN_RIGHT)
        else:
            if p_node.left is None and p_node.right is None:  # case 00: no child
                if p_node.color == BLACK:
                    if direction == TURN_LEFT:
                        db_state = DOUBLE_BLACK_FROM_LEFT
                    else:
                        db_state = DOUBLE_BLACK_FROM_RIGHT
                # free(pNode) in C
                p_node_ptr.ptr = None
                gen_one_image("After deleting", num_val)
                return db_state
            elif p_node.left is None and p_node.right is not None:  # case 01: only right
                tmp = p_node.right
                assert p_node.color == BLACK and p_node.right.color == RED
                p_node.right.color = BLACK
                # free(pNode) in C
                p_node_ptr.ptr = tmp
                p_node = tmp
            elif p_node.left is not None and p_node.right is None:  # case 10: only left
                # case 10
                tmp = p_node.left
                assert p_node.color == BLACK and p_node.left.color == RED
                p_node.left.color = BLACK
                # free(pNode) in C
                p_node_ptr.ptr = tmp
                p_node = tmp
            else:  # case 11:  with two children
                # Get p_node's in-order predecessor, which is right-most node in its left sub-tree.
                p_predecessor = _bitree_max_value_node(p_node.left)

                # (Swapping is done for clearer debugging output)
                # Swap the values of the node pointed to by p_node and its in-order predecessor
                p_node.value, p_predecessor.value = p_predecessor.value, p_node.value

                gen_one_image("After swapping, recursively delete", p_predecessor.value.num_val)

                # Now, num_val is in left sub-tree. Let us recursively delete it.
                # Temporarily, the whole binary search tree is at an inconsistent state.
                # It will become consistent when the deletion is really done.
                db_state = _recursive_rb_tree_delete(p_root, NodePtrRef(p_node, "left"),
                                                     p_predecessor.value.num_val, p_cnt, TURN_LEFT)
        assert p_node
        # The deleted node has been replaced with a non-null node.
        # If no double black or already fixed in lower tree nodes, return NO_DOUBLE_BACK
        if db_state == NO_DOUBLE_BACK:
            p_node.visited = 0
            return NO_DOUBLE_BACK
        # Try to fix the double black propagated from downwards
        fixed = 0
        if db_state == DOUBLE_BLACK_FROM_LEFT:  # from its left child
            #           (*pNodePtr)
            #               |
            #               |
            #               v
            #              Node
            #             /      \
            #            /        \
            #     Deleted (B)    Sibling (R or B)
            if has_red_right(p_node):
                fixed = _fix_red_right_sibling_in_deletion(p_root, p_node_ptr, graph_name, file_name, p_cnt)
            elif has_black_right(p_node) and p_node.right:
                fixed = _fix_black_right_sibling_in_deletion(p_root, p_node_ptr, graph_name, file_name, p_cnt)
        elif db_state == DOUBLE_BLACK_FROM_RIGHT:  # from its right child
            #               (*pNodePtr)
            #                   |
            #                   |
            #                   v
            #                  Node
            #                 /      \
            #                /        \
            #     Sibling (R or B)    Deleted (B)
            if has_red_left(p_node):
                fixed = _fix_red_left_sibling_in_deletion(p_root, p_node_ptr, graph_name, file_name, p_cnt)
            elif has_black_left(p_node) and p_node.left:
                fixed = _fix_black_left_sibling_in_deletion(p_root, p_node_ptr, graph_name, file_name, p_cnt)
        # If fixed, reset the state to be NO_DOUBLE_BACK
        if fixed:
            db_state = NO_DOUBLE_BACK
        # For algorithm visualization
        if db_state != NO_DOUBLE_BACK:
            # double black's view point
            gen_one_image("Propagate the double black upwards to", p_node.value.num_val)
        else:
            gen_one_image("After fixing the double black at the child of ", p_node.value.num_val)
        # The violation cannot be fixed, propagate it upwards.
        if not fixed:
            if direction == TURN_LEFT:
                db_state = DOUBLE_BLACK_FROM_LEFT
            else:
                db_state = DOUBLE_BLACK_FROM_RIGHT
        # It is not on stack
        p_node.visited = 0
    return db_state


def rb_tree_delete(p_root: NodePtrRef, p_node_ptr: NodePtrRef, num_val: int, p_cnt: Counter) -> None:
    _recursive_rb_tree_delete(p_root, p_node_ptr, num_val, p_cnt, TURN_LEFT)
    p_node = p_node_ptr.ptr
    if p_node:
        p_node.color = BLACK


# ######################################## IsRBTree() ############################################

def _check_rb_tree(p_node: RBTreeNodePtr) -> int:
    if p_node:
        # Property 2: a node is either BLACK or RED
        if p_node.color != BLACK and p_node.color != RED:
            return 0

        if p_node.color == RED:
            # Property 3: a red node shouldn't have any red child.
            if has_red_left(p_node) or has_red_right(p_node):
                return 0

        # Property 4: The left and right subtrees have the same black height.
        if rb_tree_black_height(p_node.left) != rb_tree_black_height(p_node.right):
            return 0

        # Property 5: All null nodes are black.  See has_black_left() and has_black_right()

        # Recursively check left and right subtrees
        if _check_rb_tree(p_node.left) == 0:
            return 0

        if _check_rb_tree(p_node.right) == 0:
            return 0
    return 1


def is_rb_tree(root: RBTreeNodePtr) -> int:
    """
    This function returns 1 when root is a legal RB tree.
    Otherwise, it returns 0.
    """
    if root:
        # Property 1: the root is black.
        if root.color != BLACK:
            return 0
        rb_tree_reset_black_height(root)
        # Check other properties
        return _check_rb_tree(root)
    else:
        return 1
