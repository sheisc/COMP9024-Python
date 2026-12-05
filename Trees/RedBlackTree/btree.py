"""
    Convert a red-black tree into a 2-3-4 tree (Python port of BTree.h / BTree.c).
"""
from __future__ import annotations
from typing import Optional

from red_black_tree import RBTreeNodePtr, BLACK, has_red_left, has_red_right

# 2-3-4 Tree:  a special case of a B-tree
NUM_OF_KEYS = 3
NUM_OF_CHILDREN = 4

BTREE_NODE_NAME_LEN = 1024


class BTreeNode:
    def __init__(self) -> None:
        # one slot more than NUM_OF_KEYS
        self.keys: list[int] = [0] * (NUM_OF_KEYS + 1)
        self.children: list[Optional[BTreeNode]] = [None] * NUM_OF_CHILDREN
        # the number of keys stored in this node
        self.nk = 0
        # whether this node is the leaf node
        self.leaf = 0
        #
        self.visited = 0


def create_btree() -> BTreeNode:
    return BTreeNode()


def release_btree(root: Optional[BTreeNode]) -> None:
    # free() in C; Python's garbage collector reclaims the nodes.
    if root:
        nk = root.nk
        for i in range(nk + 1):
            release_btree(root.children[i])


def _set_key_at_index(p_node: BTreeNode, key: int, i: int) -> None:
    assert 0 <= i < NUM_OF_KEYS
    p_node.keys[i] = key


def _set_child_at_index(p_node: BTreeNode, child: Optional[BTreeNode], i: int) -> None:
    assert 0 <= i < NUM_OF_CHILDREN
    p_node.children[i] = child


def _set_number_of_keys(p_node: BTreeNode, nk: int) -> None:
    p_node.nk = nk


def _set_leaf_status(p_node: BTreeNode, leaf: int) -> None:
    p_node.leaf = leaf


def get_number_of_children(root: Optional[BTreeNode]) -> int:
    if root:
        nc = root.nk + 1
        # if nc > NUM_OF_CHILDREN:
        #     nc = NUM_OF_CHILDREN
        return nc
    else:
        return 0


def get_btree_node_name(root: BTreeNode) -> str:
    """e.g., "10_20_30" for a node with three keys (C: snprintf() into a buffer)"""
    nk = root.nk
    parts = []
    for i in range(nk):
        if i != nk - 1:
            parts.append(f"{root.keys[i]}_")
        else:
            parts.append(f"{root.keys[i]}")
    return "".join(parts)[:BTREE_NODE_NAME_LEN - 1]


def rb_tree_to_234_tree(root: RBTreeNodePtr) -> Optional[BTreeNode]:
    if root:
        assert root.color == BLACK
        p_node = create_btree()
        if has_red_left(root) and has_red_right(root):
            #
            #        root (Black)
            #        /   \                         (red1,  root,  red2)
            #       /     \                        /     |       |    \
            #     red1    red2        ---->       /      |       |     \
            #    / \      / \                    /       |       |      \
            #   /   \    /   \                  r1L     r1R      r2L    r2R
            # r1L   r1R r2L   r2R
            #
            red1_left = rb_tree_to_234_tree(root.left.left)
            red1_right = rb_tree_to_234_tree(root.left.right)
            red2_left = rb_tree_to_234_tree(root.right.left)
            red2_right = rb_tree_to_234_tree(root.right.right)
            #
            _set_key_at_index(p_node, root.left.value.num_val, 0)
            _set_key_at_index(p_node, root.value.num_val, 1)
            _set_key_at_index(p_node, root.right.value.num_val, 2)

            _set_number_of_keys(p_node, 3)

            _set_child_at_index(p_node, red1_left, 0)
            _set_child_at_index(p_node, red1_right, 1)
            _set_child_at_index(p_node, red2_left, 2)
            _set_child_at_index(p_node, red2_right, 3)

            _set_leaf_status(p_node, int(not (red1_left or red1_right or red2_left or red2_right)))

        elif has_red_left(root):
            #
            #        root (Black)
            #        /   \                           (red1, root)
            #       /     \                          /     |     \
            #     red1    black2       ---->        /      |      \
            #     / \                              /       |       \
            #    /   \                           r1L      r1R      black2
            #  r1L   r1R
            #
            red1_left = rb_tree_to_234_tree(root.left.left)
            red1_right = rb_tree_to_234_tree(root.left.right)
            black2 = rb_tree_to_234_tree(root.right)

            _set_key_at_index(p_node, root.left.value.num_val, 0)
            _set_key_at_index(p_node, root.value.num_val, 1)

            _set_number_of_keys(p_node, 2)

            _set_child_at_index(p_node, red1_left, 0)
            _set_child_at_index(p_node, red1_right, 1)
            _set_child_at_index(p_node, black2, 2)

            _set_leaf_status(p_node, int(not (red1_left or red1_right or black2)))

        elif has_red_right(root):
            #
            #        root (Black)
            #        /   \                             (root, red2)
            #       /     \                            /     |     \
            #    black1    red2         ---->         /      |      \
            #              / \                       /       |       \
            #             /   \                    black1    r2L      r2R
            #           r2L   r2R
            #
            black1 = rb_tree_to_234_tree(root.left)
            red2_left = rb_tree_to_234_tree(root.right.left)
            red2_right = rb_tree_to_234_tree(root.right.right)

            _set_key_at_index(p_node, root.value.num_val, 0)
            _set_key_at_index(p_node, root.right.value.num_val, 1)

            _set_number_of_keys(p_node, 2)

            _set_child_at_index(p_node, black1, 0)
            _set_child_at_index(p_node, red2_left, 1)
            _set_child_at_index(p_node, red2_right, 2)

            _set_leaf_status(p_node, int(not (black1 or red2_left or red2_right)))

        else:
            #
            #        root (Black)                    (root)
            #        /   \             ---->         /    \
            #       /     \                         /      \
            #    black1    black2                 black1    black2
            #
            black1 = rb_tree_to_234_tree(root.left)
            black2 = rb_tree_to_234_tree(root.right)

            _set_key_at_index(p_node, root.value.num_val, 0)

            _set_number_of_keys(p_node, 1)

            _set_child_at_index(p_node, black1, 0)
            _set_child_at_index(p_node, black2, 1)

            _set_leaf_status(p_node, int(not (black1 or black2)))
        return p_node

    else:
        return None
