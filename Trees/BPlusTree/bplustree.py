"""B+ tree (insert, delete, traverse, range query). Python port of BPlusTree.c / BPlusTree.h."""
from __future__ import annotations

from typing import Optional, Union

from bplustree2dot import bplustree_gen_one_image

# For non-root BPlusTree nodes, the range of the number of keys
#
#     [MIN_NUM_OF_KEYS, MAX_NUM_OF_KEYS]


def MIN_NUM_OF_KEYS(md: int) -> int:
    return md - 1


def MAX_NUM_OF_KEYS(md: int) -> int:
    return 2 * md - 1


# md-way tree, except the root
def MIN_NUM_OF_CHILDREN(md: int) -> int:
    return md


def MAX_NUM_OF_CHILDREN(md: int) -> int:
    return 2 * md


UNUSED_SLOT_KEY_VALUE = -1

# The C code uses the following preprocessor switches (#define / #ifdef)
ENABLE_OUT_OF_ORDER_TEST = False

ENABLE_TEST_OUTPUT = True

USE_KEY_VALUE_GAP_FOR_TESTING = True

KEY_VALUE_GAP_FOR_TESTING = 9

# for BPlusTree-related API, visible to users
BPlusTreeKeyTy = int
BPlusTreeValueTy = int


class BPlusTreeNode:
    def __init__(self, min_degree: int, is_leaf: int) -> None:
        # md:  minimum degree.
        #      at least md-way tree
        # For non-root nodes, md is the minimum number of children of a BPlusTree node.
        self.md: int = min_degree
        # The number of keys stored in this node.
        #     md - 1 <= nk <= 2 * md - 1
        self.nk: int = 0
        # FIXME: B+ Tree
        # one more key
        self.keys: list[BPlusTreeKeyTy] = [0] * (MAX_NUM_OF_KEYS(min_degree) + 1)
        # union {
        #     struct BPlusTreeNode **pChildren;
        #     BPlusTreeKeyTy *values;
        # }
        # (1) For internal nodes,
        #     'p_children' is a list of BPlusTreeNode.
        # (2) For leaf nodes,
        #     'p_children' is a list of DataPointers (values, i.e. ints).
        self.p_children: list[Union["BPlusTreeNode", BPlusTreeValueTy, None]] = \
            [None] * MAX_NUM_OF_CHILDREN(min_degree)
        # whether this node is the leaf node
        self.is_leaf: int = is_leaf
        # whether the node has been visited
        self.visited: int = 0
        # the next leaf node (linked list of leaf nodes)
        self.next: Optional[BPlusTreeNode] = None


class BPlusTree:
    def __init__(self, min_degree: int) -> None:
        # The root node of a BPlusTree is treated differently from other nodes.
        self.root: Optional[BPlusTreeNode] = None
        # For non-root nodes, min_degree is the minimum number of children of a BPlusTree node
        self.min_degree: int = min_degree


_img_count = 0


def _gen_image(p_bplustree: BPlusTree) -> None:
    global _img_count
    if ENABLE_TEST_OUTPUT:
        bplustree_gen_one_image(p_bplustree, "BPlusTree", "images/BPlusTree", _img_count)
        _img_count += 1


############################# BPlusTreeNode #############################

def _as_value(v) -> BPlusTreeValueTy:
    """(BPlusTreeValueTy) pChildren[i] in C: NULL is 0."""
    return 0 if v is None else v


def _get_value(p_node: BPlusTreeNode, i: int) -> BPlusTreeValueTy:
    if p_node.is_leaf:
        return _as_value(p_node.p_children[i])
    else:
        cur = p_node.p_children[i]
        while not cur.is_leaf:
            cur = cur.p_children[cur.nk]
        return _as_value(cur.p_children[cur.nk])


def _update_extra_slot_in_leaf(p_node: BPlusTreeNode, i: int, val: BPlusTreeValueTy) -> None:
    """
    A leaf node contains an extra slot to store a key-value pair from one of its ancestor nodes.
    Update the extra slot with (p_node.keys[i], val).
    """
    if not p_node.is_leaf:
        cur = p_node.p_children[i]
        while not cur.is_leaf:
            cur = cur.p_children[cur.nk]
        cur.keys[cur.nk] = p_node.keys[i]
        cur.p_children[cur.nk] = val


def _create_bplustree_node(min_degree: int, is_leaf: int) -> BPlusTreeNode:
    return BPlusTreeNode(min_degree, is_leaf)


def _free_one_node(p_node: BPlusTreeNode) -> None:
    """In C, free() the node; here we only drop the references it holds."""
    p_node.p_children = []
    p_node.keys = []


def _release_bplustree_node(p_node: Optional[BPlusTreeNode]) -> None:
    if p_node:
        for i in range(p_node.nk + 1):
            if not p_node.is_leaf:
                _release_bplustree_node(p_node.p_children[i])
        _free_one_node(p_node)


# A linear search version ("#if 0" in the C code):
#
# def _find_key_in_cur_node(p_node, k):
#     i = 0
#     while i < p_node.nk and p_node.keys[i] < k:
#         i += 1
#     if i >= p_node.nk or p_node.keys[i] > k:  # not found
#         return False, i
#     else:
#         return True, i

def _find_key_in_cur_node(p_node: BPlusTreeNode, k: BPlusTreeKeyTy) -> tuple[bool, int]:
    """
    Binary search.

    The array elements p_node.keys[0 .. p_node.nk - 1] are in ascending order.

    This function returns (True, index) when k is found,
    index is the index of the found element.
    If there are more than one k in p_node.keys[], it returns the leftmost one.

    Otherwise it returns (False, index), with index being either p_node.nk or the index of
    the first element in p_node.keys[] which is larger than k.

    (In C, the index is returned via the pointer parameter pIndex.)
    """
    # [left, right)
    left = 0
    right = p_node.nk
    while left < right:
        mid = left + (right - left) // 2
        if p_node.keys[mid] < k:
            left = mid + 1
        else:
            right = mid
    return (right < p_node.nk and p_node.keys[right] == k), right


def _print_kv(k: BPlusTreeKeyTy, v: BPlusTreeValueTy) -> None:
    if ENABLE_TEST_OUTPUT:
        print("%9d  %9d " % (k, v))
    if USE_KEY_VALUE_GAP_FOR_TESTING:
        assert v == k + KEY_VALUE_GAP_FOR_TESTING


def _is_full(p_node: BPlusTreeNode) -> bool:
    assert p_node
    return p_node.nk == 2 * p_node.md - 1


def _node_traverse(p_node: Optional[BPlusTreeNode]) -> None:
    if p_node:
        i = 0
        while i < p_node.nk:
            if not p_node.is_leaf:
                _node_traverse(p_node.p_children[i])
            k = p_node.keys[i]
            v = _get_value(p_node, i)
            _print_kv(k, v)
            i += 1
        # right-most child
        if not p_node.is_leaf:
            _node_traverse(p_node.p_children[i])


def _node_search(p_node: Optional[BPlusTreeNode], k: BPlusTreeKeyTy) \
        -> tuple[Optional[BPlusTreeNode], Optional[BPlusTreeValueTy]]:
    """Returns (node, value); (None, None) if not found. (C returns the value via pVal.)"""
    if not p_node:
        return None, None
    else:
        found, i = _find_key_in_cur_node(p_node, k)
        if found:
            return p_node, _get_value(p_node, i)
        else:
            # not found:  recursively search the child
            if not p_node.is_leaf:
                return _node_search(p_node.p_children[i], k)
            else:
                return None, None


####################################### Insert() #######################################

def _split_full_child(p_bplustree: BPlusTree, p_parent: BPlusTreeNode, i: int, p_child: BPlusTreeNode) -> None:
    """
    Split the keys in a full child node p_child into three parts.
    (1) the first (md - 1) keys are kept in the child
    (2) the middle key is moved to its parent
    (3) create a right sibling for saving the last (md - 1) keys.
    """
    md = p_child.md
    assert p_child.nk == (2 * md - 1)
    p_sibling = _create_bplustree_node(md, p_child.is_leaf)
    # set the number of keys in p_sibling to be (md - 1)
    p_sibling.nk = md - 1

    # Copy md slots from p_child to p_sibling.
    for j in range(p_sibling.nk + 1):
        p_sibling.keys[j] = p_child.keys[j + md]
        p_sibling.p_children[j] = p_child.p_children[j + md]

    # create space for p_sibling in p_parent.p_children[]
    for j in range(p_parent.nk, i, -1):
        p_parent.p_children[j + 1] = p_parent.p_children[j]
    # insert p_sibling at index (i+1)
    p_parent.p_children[i + 1] = p_sibling

    # create space for p_child.keys[md - 1] in p_parent.keys[]
    for j in range(p_parent.nk - 1, i - 1, -1):
        p_parent.keys[j + 1] = p_parent.keys[j]
    # insert p_child.keys[md-1] at index i
    p_parent.keys[i] = p_child.keys[md - 1]

    # one more key in the parent node
    p_parent.nk += 1
    # only (md - 1) left in the child node
    p_child.nk = md - 1

    # If it is leaf, update the linked list of leaf nodes.
    if p_child.is_leaf:
        p_sibling.next = p_child.next
        p_child.next = p_sibling
    _gen_image(p_bplustree)


def bplustree_node_insert_non_full(p_bplustree: BPlusTree, p_node: BPlusTreeNode,
                                   k: BPlusTreeKeyTy, v: BPlusTreeValueTy) -> None:
    assert p_node

    found, i = _find_key_in_cur_node(p_node, k)
    if found:
        return
    assert i >= p_node.nk or p_node.keys[i] > k
    if p_node.is_leaf:
        # create space when needed
        for j in range(p_node.nk, i - 1, -1):
            p_node.keys[j + 1] = p_node.keys[j]
            p_node.p_children[j + 1] = p_node.p_children[j]
        p_node.keys[i] = k
        p_node.p_children[i] = v
        p_node.nk += 1
    else:
        if _is_full(p_node.p_children[i]):
            _split_full_child(p_bplustree, p_node, i, p_node.p_children[i])
            # After split, p_node.keys[i] has been changed.
            if p_node.keys[i] == k:
                return
            # See which child to follow.
            if p_node.keys[i] < k:
                i += 1
        bplustree_node_insert_non_full(p_bplustree, p_node.p_children[i], k, v)


###################################### delete() ######################################

def bplustree_node_delete_from_leaf_node(p_node: BPlusTreeNode, i: int) -> None:
    """
    Delete p_node.keys[i] in a leaf node.

    (1) If it has a parent node, to make sure there are more than (md - 1) keys left,

        _node_fill() is called when necessary while traversing a B+ tree from the root to the leaf.

    (2) If it is the root node,
        no constraint on the number of keys in the root node.
    """
    assert p_node.is_leaf
    # FIXME: B+ Tree
    for j in range(i + 1, p_node.nk + 1):
        p_node.keys[j - 1] = p_node.keys[j]
        p_node.p_children[j - 1] = p_node.p_children[j]
    p_node.nk -= 1


def bplustree_node_delete_from_non_leaf_node(p_node: BPlusTreeNode, i: int) -> None:
    """
    Delete p_node.keys[i] when p_node is not a leaf.

    (1) Replace p_node.keys[i] with its predecessor in traversal if p_node.p_children[i] has at least md keys.

    (2) Replace p_node.keys[i] with its successor in traversal if p_node.p_children[i+1] has at least md keys.

    (3) If both (1) and (2) fail, merge p_node.p_children[i] and p_node.p_children[i + 1].
        Then recursively delete the key from p_node.p_children[i].
    """
    assert not p_node.is_leaf

    k = p_node.keys[i]
    md = p_node.md

    if p_node.p_children[i].nk >= md:
        pred_node = _get_predecessor(p_node, i)
        pred_key = pred_node.keys[pred_node.nk - 1]
        p_node.keys[i] = pred_key
        _update_extra_slot_in_leaf(p_node, i, pred_node.p_children[pred_node.nk - 1])
        _node_delete(p_node.p_children[i], pred_key)
    elif p_node.p_children[i + 1].nk >= md:
        succ_node = _get_successor(p_node, i)
        succ_key = succ_node.keys[0]
        p_node.keys[i] = succ_key
        _update_extra_slot_in_leaf(p_node, i, succ_node.p_children[0])
        _node_delete(p_node.p_children[i + 1], succ_key)
    else:
        # Merge p_node.p_children[i], p_node.keys[i], and p_node.p_children[i+1]
        _node_merge(p_node, i)
        # the key k is now in p_node.p_children[i]
        _node_delete(p_node.p_children[i], k)


def _node_delete(p_node: BPlusTreeNode, k: BPlusTreeKeyTy) -> None:
    found, i = _find_key_in_cur_node(p_node, k)
    if found:
        # k is at p_node.keys[i]
        if p_node.is_leaf:
            bplustree_node_delete_from_leaf_node(p_node, i)
        else:
            bplustree_node_delete_from_non_leaf_node(p_node, i)
    else:
        # k is not in the current node p_node.keys[]
        if p_node.is_leaf:
            return
        md = p_node.md
        last = (i == p_node.nk)
        if p_node.p_children[i].nk < md:
            _node_fill(p_node, i)
        # After _node_fill(), p_node.nk (the number of keys in p_node) might change.
        # When merging two children, one key node in the parent node is also pulled down.
        if last and i > p_node.nk:
            _node_delete(p_node.p_children[i - 1], k)
        else:
            _node_delete(p_node.p_children[i], k)


def _get_predecessor(p_node: BPlusTreeNode, i: int) -> BPlusTreeNode:
    """Return the predecessor of p_node.keys[i] in a BPlusTree"""
    cur_node = p_node.p_children[i]
    while not cur_node.is_leaf:
        # move to the right-most child
        cur_node = cur_node.p_children[cur_node.nk]
    return cur_node


def _get_successor(p_node: BPlusTreeNode, i: int) -> BPlusTreeNode:
    """Return the successor of p_node.keys[i] in a BPlusTree"""
    cur_node = p_node.p_children[i + 1]
    while not cur_node.is_leaf:
        # move to the left-most child
        cur_node = cur_node.p_children[0]
    return cur_node


def _borrow_from_previous(p_node: BPlusTreeNode, index: int) -> None:
    """
    Borrow one key from p_node.children[index - 1] to p_node.children[index].

    p_node:
                        keys[index - 1]              keys[index]
        pChildren[index-1]             pChildren[index]
          (pSibling)                     (pChild)
    """
    p_child = p_node.p_children[index]
    p_sibling = p_node.p_children[index - 1]
    assert p_child.is_leaf == p_sibling.is_leaf

    # Shift all elements one position to the right
    for i in range(p_child.nk, -1, -1):
        p_child.keys[i + 1] = p_child.keys[i]
        p_child.p_children[i + 1] = p_child.p_children[i]
    # insert p_node.keys[index - 1] in p_child.keys[0]
    p_child.keys[0] = p_node.keys[index - 1]
    # insert p_sibling.p_children[p_sibling.nk] in p_child.p_children[0]
    p_child.p_children[0] = p_sibling.p_children[p_sibling.nk]

    # move p_sibling.keys[p_sibling.nk - 1] to p_node.keys[index - 1]
    p_node.keys[index - 1] = p_sibling.keys[p_sibling.nk - 1]

    p_child.nk += 1
    p_sibling.nk -= 1


def _borrow_from_next(p_node: BPlusTreeNode, index: int) -> None:
    """
    Borrow one key from p_node.children[index + 1] to p_node.children[index].

    p_node:
                        keys[index]              keys[index + 1]
        pChildren[index]             pChildren[index + 1]
          (pChild)                     (pSibling)
    """
    p_child = p_node.p_children[index]
    p_sibling = p_node.p_children[index + 1]
    # they are both internal or both leaf nodes
    assert p_child.is_leaf == p_sibling.is_leaf

    # insert p_node.keys[index] the end of p_child.keys[]
    p_child.keys[p_child.nk] = p_node.keys[index]

    # move p_sibling.keys[0] to p_node.keys[index]
    p_node.keys[index] = p_sibling.keys[0]

    # If p_child is leaf,
    #     save its ancestor's key and value.
    #
    # If it is internal, only p_sibling.p_children[0] needs to be saved,
    #     but the copy of  p_sibling.keys[0] is redundant.
    p_child.keys[p_child.nk + 1] = p_sibling.keys[0]
    p_child.p_children[p_child.nk + 1] = p_sibling.p_children[0]

    # remove slot 0 in its sibling
    for i in range(1, p_sibling.nk + 1):
        p_sibling.p_children[i - 1] = p_sibling.p_children[i]
        p_sibling.keys[i - 1] = p_sibling.keys[i]

    p_child.nk += 1
    p_sibling.nk -= 1


def _node_merge(p_node: BPlusTreeNode, index: int) -> None:
    """
    Merge p_node.p_children[index], p_node.keys[i], and  p_node.p_children[index + 1]
    into p_node.p_children[index].

    p_node:
                        keys[index]              keys[index + 1]
        pChildren[index]             pChildren[index + 1]
          (pChild)                     (pSibling)
    """
    p_child = p_node.p_children[index]
    p_sibling = p_node.p_children[index + 1]
    md = p_child.md
    assert p_child.is_leaf == p_sibling.is_leaf
    assert p_child.nk == md - 1

    # Insert p_node.keys[index] at the end of p_child.keys[]
    p_child.keys[md - 1] = p_node.keys[index]
    # Add p_sibling.keys[] at the end of p_child.keys[]
    for i in range(p_sibling.nk + 1):
        p_child.keys[i + md] = p_sibling.keys[i]
        p_child.p_children[i + md] = p_sibling.p_children[i]

    # delete p_node.keys[index]
    for i in range(index + 1, p_node.nk + 1):
        p_node.keys[i - 1] = p_node.keys[i]
    # delete p_node.p_children[index + 1]
    for i in range(index + 2, p_node.nk + 1):
        p_node.p_children[i - 1] = p_node.p_children[i]
    # all the keys from p_sibling + one key from p_node
    p_child.nk += p_sibling.nk + 1
    p_node.nk -= 1
    # update the linked list of leaf nodes
    if p_sibling.is_leaf:
        p_child.next = p_sibling.next
    # Only free one node
    _free_one_node(p_sibling)


def _node_fill(p_node: BPlusTreeNode, i: int) -> None:
    """
    One key in the subtree p_node.p_children[i] will be deleted.
    But p_node.p_children[i] has only (m - 1) keys.
    Try one of the follow three ways to add more keys in p_node.p_children[i].

    (1) Borrow from its prvious sibling p_node.p_children[i - 1] when i > 0
    (2) Borrow from its next sibling p_node.p_children[i + 1] when i < p_node.nk
    (3) If both (1) and (2) fail,
        merge p_node.p_children[i] and p_node.p_children[i + 1] when i < p_node.nk
        or
        merge p_node.p_children[i - 1] and p_node.p_children[i] when i == p_node.nk
    """
    md = p_node.md
    if i > 0 and p_node.p_children[i - 1].nk >= md:
        # p_node.p_children[i - 1] has more than md - 1 keys
        _borrow_from_previous(p_node, i)
    elif i < p_node.nk and p_node.p_children[i + 1].nk >= md:
        # p_node.p_children[i + 1] has more than md - 1 keys
        _borrow_from_next(p_node, i)
    else:
        if i < p_node.nk:
            # merge p_node.p_children[i] and p_node.p_children[i + 1]
            _node_merge(p_node, i)
        else:
            # merge p_node.p_children[i-1] and p_node.p_children[i]
            _node_merge(p_node, i - 1)


##################################### BPlusTree #####################################

def create_bplustree(min_degree: int) -> BPlusTree:
    assert min_degree > 0
    return BPlusTree(min_degree)


def release_bplustree(p_bplustree: Optional[BPlusTree]) -> None:
    if p_bplustree:
        _release_bplustree_node(p_bplustree.root)
        p_bplustree.root = None


def bplustree_insert(p_bplustree: BPlusTree, k: BPlusTreeKeyTy, v: BPlusTreeValueTy) -> None:
    """A new key k is always inserted at the leaf node in a BPlusTree."""
    if p_bplustree.root is None:
        p_bplustree.root = _create_bplustree_node(p_bplustree.min_degree, 1)
        p_bplustree.root.keys[0] = k
        p_bplustree.root.p_children[0] = v
        p_bplustree.root.keys[1] = UNUSED_SLOT_KEY_VALUE
        p_bplustree.root.p_children[1] = UNUSED_SLOT_KEY_VALUE
        p_bplustree.root.nk += 1
    else:
        if _is_full(p_bplustree.root):
            new_root = _create_bplustree_node(p_bplustree.min_degree, 0)
            new_root.p_children[0] = p_bplustree.root

            p_bplustree.root = new_root

            _gen_image(p_bplustree)

            _split_full_child(p_bplustree, new_root, 0, new_root.p_children[0])
            i = 0
            if new_root.keys[0] == k:
                # (the C code returns here without generating the final image)
                return
            # After split, see which child to follow
            if new_root.keys[0] < k:
                i += 1

            bplustree_node_insert_non_full(p_bplustree, new_root.p_children[i], k, v)
        else:
            bplustree_node_insert_non_full(p_bplustree, p_bplustree.root, k, v)
    _gen_image(p_bplustree)


def bplustree_traverse(p_bplustree: Optional[BPlusTree]) -> None:
    if p_bplustree:
        _node_traverse(p_bplustree.root)
        if ENABLE_TEST_OUTPUT:
            print()


def bplustree_search(p_bplustree: BPlusTree, k: BPlusTreeKeyTy) \
        -> tuple[Optional[BPlusTreeNode], Optional[BPlusTreeValueTy]]:
    """Returns (node, value). (In C, the value is returned via the pointer parameter pVal.)"""
    if p_bplustree.root:
        return _node_search(p_bplustree.root, k)
    else:
        return None, None


def bplustree_delete(p_bplustree: BPlusTree, k: BPlusTreeKeyTy) -> None:
    if p_bplustree.root is None:
        return
    _node_delete(p_bplustree.root, k)

    if p_bplustree.root.nk == 0:
        _gen_image(p_bplustree)
        tmp = p_bplustree.root
        if p_bplustree.root.is_leaf:
            p_bplustree.root = None
        else:
            p_bplustree.root = p_bplustree.root.p_children[0]
        # Only free one node
        _free_one_node(tmp)
    _gen_image(p_bplustree)


def bplustree_range_query(p_bplustree: BPlusTree, start_key: BPlusTreeKeyTy, end_key: BPlusTreeKeyTy) -> None:
    """
    Visit the linked list of leaf nodes.
    Output the key-value pairs where the keys are in [start_key, end_key]
    """
    cur_node = p_bplustree.root
    if not cur_node:
        return
    # find the leaf node which contains a key larger than or equal to start_key.
    while not cur_node.is_leaf:
        i = 0
        while i < cur_node.nk and cur_node.keys[i] < start_key:
            i += 1
        cur_node = cur_node.p_children[i]

    done = False
    while cur_node and not done:
        assert cur_node.is_leaf
        # the last leaf node does not have the extra slot
        last_index = cur_node.nk if cur_node.next else (cur_node.nk - 1)
        for i in range(last_index + 1):
            k = cur_node.keys[i]
            if k > end_key:
                done = True  # "goto func_exit" in C
                break
            if start_key <= k <= end_key:
                v = _get_value(cur_node, i)
                _print_kv(k, v)
        else:
            cur_node = cur_node.next

    # func_exit:
    if ENABLE_TEST_OUTPUT:
        print()
