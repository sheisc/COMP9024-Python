"""
    Red-black tree with a parent field in each node (Python port of RedBlackTree.h / RedBlackTree.c).
"""
from __future__ import annotations
import sys
from enum import IntEnum
from typing import Optional

TreeNodeKeyTy = int

sys.setrecursionlimit(100000)


class NodeColor(IntEnum):
    RED = 0
    BLACK = 1


RED = NodeColor.RED
BLACK = NodeColor.BLACK


class RBTreeNode:
    __slots__ = ("k", "color", "left", "right", "parent")

    def __init__(self, k: TreeNodeKeyTy, c: NodeColor) -> None:
        self.k = k
        self.color = c
        self.left: Optional[RBTreeNode] = None
        self.right: Optional[RBTreeNode] = None
        self.parent: Optional[RBTreeNode] = None


# ############################## RBTreeNode #####################################################

def _create_rb_tree_node(k: TreeNodeKeyTy, c: NodeColor) -> RBTreeNode:
    return RBTreeNode(k, c)


def _release_rb_tree_node(p_node: Optional[RBTreeNode]) -> None:
    # free() in C; Python's garbage collector reclaims the nodes.
    if p_node:
        _release_rb_tree_node(p_node.left)
        _release_rb_tree_node(p_node.right)
        p_node.left = p_node.right = p_node.parent = None


def _rb_tree_node_has_red_child(p_node: RBTreeNode) -> bool:
    return bool((p_node.left and p_node.left.color == RED) or (p_node.right and p_node.right.color == RED))


def _rb_tree_node_is_on_left(p_node: RBTreeNode) -> bool:
    assert p_node.parent
    return p_node.parent.left is p_node


# FIXME: if the node has a value, both the key-value pair should be swapped.
def _rb_tree_node_swap_keys(p_node1: RBTreeNode, p_node2: RBTreeNode) -> None:
    p_node1.k, p_node2.k = p_node2.k, p_node1.k


def _rb_tree_node_get_successor(p_node: RBTreeNode) -> RBTreeNode:
    cur = p_node
    while cur.left:
        cur = cur.left
    return cur


def _rb_tree_node_get_sibling(p_node: RBTreeNode) -> Optional[RBTreeNode]:
    if p_node.parent is None:
        return None

    if _rb_tree_node_is_on_left(p_node):
        return p_node.parent.right
    else:
        return p_node.parent.left


def _rb_tree_node_get_uncle(p_node: RBTreeNode) -> Optional[RBTreeNode]:
    if not p_node.parent or not p_node.parent.parent:
        return None

    if _rb_tree_node_is_on_left(p_node.parent):
        return p_node.parent.parent.right
    else:
        return p_node.parent.parent.left


# ############################## RBTree  #########################################################

class RBTree:
    def __init__(self) -> None:
        self.root: Optional[RBTreeNode] = None


def rb_tree_get_root(p_rb_tree: RBTree) -> Optional[RBTreeNode]:
    return p_rb_tree.root


def create_rb_tree() -> RBTree:
    return RBTree()


def release_rb_tree(p_rb_tree: RBTree) -> None:
    if p_rb_tree.root:
        _release_rb_tree_node(p_rb_tree.root)
    p_rb_tree.root = None


_left_rotation_count = 0

_right_rotation_count = 0


def get_left_rotation_count() -> int:
    return _left_rotation_count


def get_right_rotation_count() -> int:
    return _right_rotation_count


def _rb_tree_left_rotate(p_rb_tree: RBTree, p_node: RBTreeNode) -> None:
    """
    -----------------------------------------------------------------------
      Before rotation                After left rotation
    -----------------------------------------------------------------------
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
    global _left_rotation_count
    p_node_a = p_node
    p_node_c = p_node_a.right
    p_node_b = p_node_c.left
    # p_rb_tree.root
    if p_node_a is p_rb_tree.root:
        p_rb_tree.root = p_node_c
    # p_node_c
    p_node_c.parent = p_node_a.parent
    p_node_c.left = p_node_a
    if p_node_a.parent:
        if _rb_tree_node_is_on_left(p_node_a):
            p_node_a.parent.left = p_node_c
        else:
            p_node_a.parent.right = p_node_c
    # p_node_a
    p_node_a.parent = p_node_c
    p_node_a.right = p_node_b
    # p_node_b, if it is not None
    if p_node_b:
        p_node_b.parent = p_node_a
    _left_rotation_count += 1


def _rb_tree_right_rotate(p_rb_tree: RBTree, p_node: RBTreeNode) -> None:
    """
    ------------------------------------------------------------------------
      Before rotation                           After right rotation
    ------------------------------------------------------------------------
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
    global _right_rotation_count
    p_node_c = p_node
    p_node_a = p_node_c.left
    p_node_b = p_node_a.right
    # p_rb_tree.root
    if p_node_c is p_rb_tree.root:
        p_rb_tree.root = p_node_a
    # p_node_a
    p_node_a.parent = p_node_c.parent
    if p_node_c.parent:
        if _rb_tree_node_is_on_left(p_node_c):
            p_node_c.parent.left = p_node_a
        else:
            p_node_c.parent.right = p_node_a
    p_node_a.right = p_node_c
    # p_node_c
    p_node_c.parent = p_node_a
    p_node_c.left = p_node_b
    # p_node_b
    if p_node_b:
        p_node_b.parent = p_node_c
    _right_rotation_count += 1


def _rb_tree_fix_red_red(p_rb_tree: RBTree, p_node: RBTreeNode) -> None:
    """
    p_node is either the newly-inserted red node or a grandparent converted from black to red
    in fixing its grandchild's red-uncle red-red violation.
    """
    if p_node is p_rb_tree.root:
        p_node.color = BLACK
        return

    parent = p_node.parent

    if parent.color == RED:
        grand_parent = p_node.parent.parent
        uncle = _rb_tree_node_get_uncle(p_node)
        if uncle and uncle.color == RED:  # red uncle
            parent.color = BLACK
            uncle.color = BLACK
            grand_parent.color = RED
            _rb_tree_fix_red_red(p_rb_tree, grand_parent)
        else:  # black uncle (None is treated as black)
            if _rb_tree_node_is_on_left(parent):
                if _rb_tree_node_is_on_left(p_node):
                    # Left-Left
                    # ------------------------------------------------------------------------
                    #   Before fixing                 After fixing (one rotation + recoloring)
                    # ------------------------------------------------------------------------
                    #      grandParent (black)                         parent(black)
                    #        /                                         /    \
                    #     parent (red)                       pNode (red)  grandParent(red)
                    #     /
                    #  pNode (red)
                    # ------------------------------------------------------------------------
                    _rb_tree_right_rotate(p_rb_tree, grand_parent)
                    parent.color = BLACK
                    grand_parent.color = RED
                else:
                    # Left-Right
                    # ------------------------------------------------------------------------
                    #   Before fixing                  After fixing (two rotations + recoloring)
                    # ------------------------------------------------------------------------
                    #      grandParent (black)                       pNode (black)
                    #        /                                         /    \
                    #     parent (red)                       parent(red)    grandParent(red)
                    #        \
                    #        pNode (red)
                    # ------------------------------------------------------------------------
                    _rb_tree_left_rotate(p_rb_tree, parent)
                    _rb_tree_right_rotate(p_rb_tree, grand_parent)
                    p_node.color = BLACK
                    grand_parent.color = RED
            else:
                if _rb_tree_node_is_on_left(p_node):
                    # Right-Left
                    # ------------------------------------------------------------------------
                    #   Before fixing                  After fixing (two rotations + recoloring)
                    # ------------------------------------------------------------------------
                    #      grandParent (black)                        pNode (black)
                    #            \                                         /    \
                    #          parent (red)                   grandParent(red)   parent(red)
                    #           /
                    #        pNode (red)
                    # ------------------------------------------------------------------------
                    _rb_tree_right_rotate(p_rb_tree, parent)
                    _rb_tree_left_rotate(p_rb_tree, grand_parent)
                    p_node.color = BLACK
                    grand_parent.color = RED
                else:
                    # Right-Right
                    # ------------------------------------------------------------------------
                    #   Before fixing                 After fixing (one rotation + recoloring)
                    # ------------------------------------------------------------------------
                    #      grandParent (black)                         parent(black)
                    #            \                                         /    \
                    #           parent (red)                 grandParent(red)   pNode (red)
                    #              \
                    #             pNode (red)
                    # ------------------------------------------------------------------------
                    _rb_tree_left_rotate(p_rb_tree, grand_parent)
                    parent.color = BLACK
                    grand_parent.color = RED


def _rb_tree_fix_double_black(p_rb_tree: RBTree, p_node: RBTreeNode) -> None:
    """
    p_node points to a node marked as double black indicating where the imbalance occurs.
    It can either be the node to be deleted or its ancestor when the imbalance propagated
    from bottom to up.
    """
    if p_node is p_rb_tree.root:
        return

    sibling = _rb_tree_node_get_sibling(p_node)
    parent = p_node.parent

    assert sibling is not None
    assert p_node.color == BLACK
    if sibling.color == RED:
        # Since p_node is black and sibling is red, we have the following constraints.
        #
        # 1 sibling must have two black nephews (not None)
        # 2 parent is BLACK
        assert parent.color == BLACK
        assert sibling.left and sibling.left.color == BLACK
        assert sibling.right and sibling.right.color == BLACK
        if _rb_tree_node_is_on_left(sibling):
            # ------------------------------------------------------------------------
            #   Before fixing                 After fixing (one rotation + recoloring)
            # ------------------------------------------------------------------------
            #        parent (B)                              sibling (B)
            #         /    \                                 /    \
            #  sibling (R)  pNode (B)                           parent (R)
            #        \                                             /    \
            #     nephew (B)                                 nephew (B)   pNode (B)
            # ------------------------------------------------------------------------
            _rb_tree_right_rotate(p_rb_tree, parent)
        else:
            # ------------------------------------------------------------------------
            #   Before fixing                 After fixing (one rotation + recoloring)
            # ------------------------------------------------------------------------
            #       parent (B)                                  sibling (B)
            #        /    \                                     /
            #  pNode (B)    sibling (R)                   parent (R)
            #              /                                 /  \
            #           nephew (B)                   pNode (B)   nephew (B)
            # ------------------------------------------------------------------------
            _rb_tree_left_rotate(p_rb_tree, parent)
        parent.color = RED
        sibling.color = BLACK
        # After left/right rotation,
        # the red-sibling problem has been converted to the black-sibling and red-parent problem.
        _rb_tree_fix_double_black(p_rb_tree, p_node)
    else:
        if _rb_tree_node_has_red_child(sibling):
            # the imbalance of black height can be fixed locally
            nephew = None
            if sibling.left and sibling.left.color == RED:
                nephew = sibling.left
                # one red nephew is on the sibling's left (one or two red nephews)
                if _rb_tree_node_is_on_left(sibling):
                    # ------------------------------------------------------------------------
                    #   Before fixing                 After fixing (one rotation + recoloring)
                    # ------------------------------------------------------------------------
                    #            parent                            sibling
                    #         /         \                        /         \
                    #   sibling (B)     pNode (B)          nephew (B)       parent (B)
                    #       /                                                 \
                    #   nephew (R)                                          pNode(B)
                    # ------------------------------------------------------------------------
                    _rb_tree_right_rotate(p_rb_tree, parent)
                    nephew.color = BLACK
                    sibling.color = parent.color
                    parent.color = BLACK
                else:
                    # ------------------------------------------------------------------------
                    #   Before fixing                 After fixing (two rotation + recoloring)
                    # ------------------------------------------------------------------------
                    #            parent                            nephew
                    #         /         \                        /         \
                    #   pNode (B)     sibling (B)           parent (B)     sibling (B)
                    #                 /                       /
                    #              nephew (R)             pNode(B)
                    # ------------------------------------------------------------------------
                    _rb_tree_right_rotate(p_rb_tree, sibling)
                    _rb_tree_left_rotate(p_rb_tree, parent)
                    nephew.color = parent.color
                    parent.color = BLACK
            else:
                nephew = sibling.right
                # the only red nephew is on the sibling's right
                if _rb_tree_node_is_on_left(sibling):
                    # ------------------------------------------------------------------------
                    #   Before fixing                 After fixing (two rotations + recoloring)
                    # ------------------------------------------------------------------------
                    #            parent                            nephew
                    #         /         \                        /         \
                    #   sibling (B)    pNode (B)           sibling (B)     parent (B)
                    #         \                                               \
                    #         nephew (R)                                     pNode (B)
                    # ------------------------------------------------------------------------
                    _rb_tree_left_rotate(p_rb_tree, sibling)
                    _rb_tree_right_rotate(p_rb_tree, parent)
                    nephew.color = parent.color
                    parent.color = BLACK
                else:
                    # ------------------------------------------------------------------------
                    #   Before fixing                 After fixing (one rotation + recoloring)
                    # ------------------------------------------------------------------------
                    #            parent                            sibling
                    #         /         \                        /         \
                    #   pNode (B)     sibling (B)           parent (B)     nephew (B)
                    #                     \                    /
                    #                   nephew (R)          pNode(B)
                    # ------------------------------------------------------------------------
                    _rb_tree_left_rotate(p_rb_tree, parent)
                    nephew.color = BLACK
                    sibling.color = parent.color
                    parent.color = BLACK
        else:  # no red nephew
            sibling.color = RED
            if parent.color == BLACK:
                _rb_tree_fix_double_black(p_rb_tree, parent)
            else:
                # compensate the loss of black height in its children
                parent.color = BLACK


def _rb_tree_delete_node(p_rb_tree: RBTree, p_node: RBTreeNode) -> None:
    """
    p_node is the node to be deleted.
    """
    p_replacement = None
    parent = p_node.parent

    if p_node.left is None and p_node.right is None:  # p_node has no child
        if p_node is p_rb_tree.root:
            p_rb_tree.root = None
        else:
            if p_node.color == BLACK:  # Need to fix double black when deleting a black node
                _rb_tree_fix_double_black(p_rb_tree, p_node)
            # detach from its parent
            if _rb_tree_node_is_on_left(p_node):
                parent.left = None
            else:
                parent.right = None
        # free(pNode) in C
    elif p_node.left and p_node.right:  # p_node has two children
        # p_replacement is p_node's in-order successor, the left-most node in p_node's right subtree.
        # So, p_replacement has no more than one child.
        # After swapping, a two-child problem is converted into one-child or zero-child problem.
        p_replacement = _rb_tree_node_get_successor(p_node.right)
        _rb_tree_node_swap_keys(p_replacement, p_node)
        assert not (p_replacement.left and p_replacement.right)
        _rb_tree_delete_node(p_rb_tree, p_replacement)
    else:  # p_node has only one child.
        # According to the red-black tree's properties, it means that
        #
        # 1 p_node's color must be black.
        # 2 Its child's color must be RED when p_node has only one child.
        # 3 There are only two nodes in the subtree pointed to by p_node.
        p_replacement = p_node.left if p_node.left else p_node.right
        assert p_node.color == BLACK
        assert p_replacement.color == RED

        if p_node is p_rb_tree.root:
            # After deletion, there will be only one node.
            p_node.k = p_replacement.k
            p_node.left = None
            p_node.right = None
            # free(pReplacement) in C
        else:
            # p_node is not root.
            # So its parent is not None.
            # Replace p_node with p_replacement
            if _rb_tree_node_is_on_left(p_node):
                parent.left = p_replacement
            else:
                parent.right = p_replacement
            # free(pNode) in C
            p_replacement.parent = parent
            p_replacement.color = BLACK


def _rb_tree_inorder_traverse(p_rb_tree: RBTree, p_node: Optional[RBTreeNode]) -> None:
    if p_node:
        _rb_tree_inorder_traverse(p_rb_tree, p_node.left)
        print(f"{p_node.k} ", end="")
        _rb_tree_inorder_traverse(p_rb_tree, p_node.right)


def rb_tree_search(p_rb_tree: RBTree, k: TreeNodeKeyTy) -> Optional[RBTreeNode]:
    """
    If k is found
        return the node which contains k (e.g., see rb_tree_delete()).
    else
        return the last node while traversing (e.g., see rb_tree_insert()).
    """
    cur = p_rb_tree.root
    while cur:
        if k < cur.k:
            if cur.left:
                cur = cur.left
            else:
                break
        elif k == cur.k:
            break
        else:
            if cur.right:
                cur = cur.right
            else:
                break
    return cur


def rb_tree_insert(p_rb_tree: RBTree, k: TreeNodeKeyTy) -> None:
    if p_rb_tree.root is None:
        p_rb_tree.root = _create_rb_tree_node(k, BLACK)
    else:
        p_node = rb_tree_search(p_rb_tree, k)
        if p_node.k == k:
            return
        # create new_node and insert it into p_node
        new_node = _create_rb_tree_node(k, RED)
        new_node.parent = p_node
        if k < p_node.k:
            p_node.left = new_node
        else:
            p_node.right = new_node
        # Fix violations
        _rb_tree_fix_red_red(p_rb_tree, new_node)


def rb_tree_delete(p_rb_tree: RBTree, k: TreeNodeKeyTy) -> None:
    if p_rb_tree.root is None:
        return

    p_node = rb_tree_search(p_rb_tree, k)

    if p_node.k != k:
        return
    _rb_tree_delete_node(p_rb_tree, p_node)


def rb_tree_print_in_order(p_rb_tree: RBTree) -> None:
    _rb_tree_inorder_traverse(p_rb_tree, p_rb_tree.root)
    print()


# ########################################### IsRBTree() ##################################

def rb_tree_black_height(p_node: Optional[RBTreeNode]) -> int:
    if p_node:
        left_len = rb_tree_black_height(p_node.left)
        right_len = rb_tree_black_height(p_node.right)
        assert left_len == right_len
        if p_node.color == BLACK:
            return 1 + left_len
        else:
            return left_len
    else:
        return 0


def _check_rb_tree(p_node: Optional[RBTreeNode]) -> int:
    if p_node:
        # Property 2: a node is either BLACK or RED
        if p_node.color != BLACK and p_node.color != RED:
            return 0

        if p_node.color == RED:
            # Property 3: a red node shouldn't have any red child.
            if _rb_tree_node_has_red_child(p_node):
                return 0

        # Property 4: The left and right subtrees have the same black height.
        if rb_tree_black_height(p_node.left) != rb_tree_black_height(p_node.right):
            return 0

        # Property 5: All null nodes are black.

        # Recursively check left and right subtrees
        if _check_rb_tree(p_node.left) == 0:
            return 0

        if _check_rb_tree(p_node.right) == 0:
            return 0
    return 1


def is_rb_tree(p_rb_tree: RBTree) -> int:
    """
    This function returns 1 when root is a legal RB tree.
    Otherwise, it returns 0.

    This function can be improved by using a table black_height[].
    """
    root = p_rb_tree.root
    if root:
        # Property 1: the root is black.
        if root.color != BLACK:
            return 0
        # Check other properties
        return _check_rb_tree(root)
    else:
        return 1
