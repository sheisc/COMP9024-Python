"""
    Splay tree (Python port of SplayTree.h / SplayTree.c).

    The C code passes 'SplayTreeNodePtr *pNodePtr' (a pointer to the pointer which
    refers to a subtree) so that functions can change which node is the root of that subtree.
    Python has no pointers to variables, so here these functions RETURN the (possibly new)
    root of the subtree, and the caller stores it back, e.g.

        C:       SplayTreeInsert(&root, k);
        Python:  root = splay_tree_insert(root, k)
"""
from __future__ import annotations
import sys
from enum import IntEnum
from typing import Optional

TreeNodeKeyTy = int

ILLEGAL_TREE_HEIGHT = -1

# Recursion depth is bounded by the tree height, but be generous.
sys.setrecursionlimit(100000)


class SplayTreeNode:
    __slots__ = ("k", "left", "right", "height")

    def __init__(self, k: TreeNodeKeyTy) -> None:
        self.k = k
        self.left: Optional[SplayTreeNode] = None
        self.right: Optional[SplayTreeNode] = None
        # for speeding up calculation of tree height during testing
        self.height = ILLEGAL_TREE_HEIGHT


SplayTreeNodePtr = Optional[SplayTreeNode]


# ############################# SplayTree #############################################
class SplayTreeOperation(IntEnum):
    SPLAY_TREE_SEARCH = 0
    SPLAY_TREE_INSERT = 1
    SPLAY_TREE_DELETE = 2


SPLAY_TREE_SEARCH = SplayTreeOperation.SPLAY_TREE_SEARCH
SPLAY_TREE_INSERT = SplayTreeOperation.SPLAY_TREE_INSERT
SPLAY_TREE_DELETE = SplayTreeOperation.SPLAY_TREE_DELETE


def _create_splay_tree_node(k: TreeNodeKeyTy) -> SplayTreeNode:
    return SplayTreeNode(k)


def _free_one_node(p_node: SplayTreeNode) -> None:
    # free(pNode) in C; Python's garbage collector reclaims unreferenced nodes.
    pass


def create_splay_tree() -> SplayTreeNodePtr:
    return None


def release_splay_tree(p_node: SplayTreeNodePtr) -> None:
    if p_node:
        release_splay_tree(p_node.left)
        release_splay_tree(p_node.right)
        _free_one_node(p_node)


def _update_height(p_node: SplayTreeNodePtr) -> None:
    if p_node:
        max_ = 0
        if p_node.left and p_node.left.height > max_:
            max_ = p_node.left.height
        if p_node.right and p_node.right.height > max_:
            max_ = p_node.right.height
        p_node.height = max_ + 1


def splay_tree_right_rotate(p_node_c: SplayTreeNode) -> SplayTreeNode:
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
    Returns NodeA, the new root of this subtree (the caller stores it in *pNodePtr).
    """
    p_node_a = p_node_c.left
    p_node_b = p_node_a.right

    p_node_a.right = p_node_c
    p_node_c.left = p_node_b
    _update_height(p_node_c)
    _update_height(p_node_a)
    # Let *pNodePtr point to NodeA
    return p_node_a


def splay_tree_left_rotate(p_node_a: SplayTreeNode) -> SplayTreeNode:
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
    Returns NodeC, the new root of this subtree (the caller stores it in *pNodePtr).
    """
    p_node_c = p_node_a.right
    p_node_b = p_node_c.left

    p_node_c.left = p_node_a
    p_node_a.right = p_node_b
    _update_height(p_node_a)
    _update_height(p_node_c)
    # Let *pNodePtr point to NodeC
    return p_node_c


def _splay(root: SplayTreeNodePtr, k: TreeNodeKeyTy, operation: SplayTreeOperation) -> SplayTreeNodePtr:
    """
    Splay() acts like a standard BST search(),
    but performs insertions, deletions, and rotations during stack unwinding in recursion.

    Returns the new root of the subtree (i.e., the new value of *pNodePtr in C).
    """
    if root is None:
        if operation == SPLAY_TREE_INSERT:
            return _create_splay_tree_node(k)
        return None

    if root.k == k:
        # Found one
        if operation == SPLAY_TREE_DELETE:
            if root.left is None:  # case 00 and case 01
                new_root = root.right
            else:  # case 10 and case 11
                # k is larger than any key in the subtree pointed to by root.left.
                # So after splay(root.left, k), the updated subtree root.left
                # will have no right child tree.
                # Then we can delete the node and merge its two subtrees.
                root.left = _splay(root.left, k, SPLAY_TREE_DELETE)
                root.left.right = root.right
                new_root = root.left
            _free_one_node(root)
            return new_root
        return root
    elif root.k > k:
        if root.left is None:
            if operation == SPLAY_TREE_INSERT:
                root.left = _create_splay_tree_node(k)
            else:
                return root
        root.left = _splay(root.left, k, operation)
        # when operation == SPLAY_TREE_DELETE, root.left might be None after _splay()
        if root.left is not None:
            root = splay_tree_right_rotate(root)
        return root
    else:
        if root.right is None:
            if operation == SPLAY_TREE_INSERT:
                root.right = _create_splay_tree_node(k)
            else:
                return root
        root.right = _splay(root.right, k, operation)
        # when operation == SPLAY_TREE_DELETE, root.right might be None after _splay()
        if root.right is not None:
            root = splay_tree_left_rotate(root)
        return root


def splay_tree_insert(root: SplayTreeNodePtr, k: TreeNodeKeyTy) -> SplayTreeNodePtr:
    """Returns the new root."""
    return _splay(root, k, SPLAY_TREE_INSERT)


def splay_tree_search(root: SplayTreeNodePtr, k: TreeNodeKeyTy) -> tuple[SplayTreeNodePtr, int]:
    """Returns (new root, 1 if found else 0)."""
    root = _splay(root, k, SPLAY_TREE_SEARCH)
    if root and root.k == k:
        return root, 1
    else:
        return root, 0


def splay_tree_delete(root: SplayTreeNodePtr, k: TreeNodeKeyTy) -> SplayTreeNodePtr:
    """Returns the new root."""
    return _splay(root, k, SPLAY_TREE_DELETE)


def splay_tree_print_in_order(root: SplayTreeNodePtr) -> None:
    if root is not None:
        splay_tree_print_in_order(root.left)
        print(f"{root.k} ", end="")
        splay_tree_print_in_order(root.right)


def splay_tree_get_height(root: SplayTreeNodePtr) -> int:
    if root is None:
        return 0
    else:
        if root.height != ILLEGAL_TREE_HEIGHT:
            return root.height
        left_depth = splay_tree_get_height(root.left)
        right_depth = splay_tree_get_height(root.right)
        max_ = left_depth if left_depth > right_depth else right_depth
        root.height = max_ + 1
        return max_ + 1
