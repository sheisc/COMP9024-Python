"""
    LfuCache: Doubly linked list + Hashtable

    The C version uses intrusive, circular doubly linked lists (struct ListHead embedded in
    the nodes) and the container_of() macro to get from a ListHead back to the enclosing node.
    Python has no pointer arithmetic, so here every ListHead stores a reference to its
    enclosing object ("owner"); container_of(ptr, type, member) becomes ptr.owner.
"""
from __future__ import annotations

import sys
from typing import Any, Iterator


# doubly linked node
class ListHead:
    def __init__(self, owner: Any = None) -> None:
        self.prev: ListHead = self
        self.next: ListHead = self
        self.owner = owner  # stand-in for container_of()


# Node in the Lfu list
class LfuNode:
    def __init__(self) -> None:
        self.lfu_link = ListHead(self)               # to form the Lfu List, in ascending order of frequency
        self.list_with_same_freq = ListHead(None)    # head node of the list with the same frequency
        self.n = 0                                   # number of nodes in list_with_same_freq
        self.freq = 0


# ItemNode, which is in both a hashtable bucket and the list_with_same_freq
class ItemNode:
    def __init__(self) -> None:
        self.key = 0
        self.value = 0
        self.freq = 0                           # access frequency, increase by 1 after put() and get()
        self.bucket_link = ListHead(self)       # in the hash bucket
        self.freq_link = ListHead(self)         # in the list which has nodes with the same frequency
        self.p_lfu_node: LfuNode | None = None  # the Lfu node which contains the list_with_same_freq


# LfuCache: Doubly linked list + Hashtable
class LfuCache:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity    # the capacity of the LfuCache
        self.num_of_keys = 0        # the current number of keys stored in the LfuCache
        self.lfu_list = ListHead()  # the least frequently used list, each entry of which is a list_with_same_freq.
        # buckets of hashtable. TBD: Its size should be determined by loadfactor.
        self.buckets = [ListHead() for _ in range(capacity)]


def for_each_entry_safe(p_list: ListHead) -> Iterator[Any]:
    """
        Traverse the entries (owners) of the list headed by p_list.
        Like the C macro, it allows deletion of the current node during traversal
        (the next node is fetched before yielding the current one).
    """
    cur = p_list.next
    while cur is not p_list:
        nxt = cur.next
        yield cur.owner
        cur = nxt


def init_list_head(lst: ListHead) -> None:
    """Init the doubly linked list"""
    lst.prev = lst
    lst.next = lst


def is_tail_node(lst: ListHead, p_entry: ListHead) -> bool:
    """Test whether p_entry is the tail node of the list."""
    return p_entry.next is lst


def insert_node(prev: ListHead, p_node: ListHead, nxt: ListHead) -> None:
    """Insert p_node in the middle of prev and next"""
    prev.next = p_node
    p_node.prev = prev
    nxt.prev = p_node
    p_node.next = nxt


def add_to_front(lst: ListHead, p_node: ListHead) -> None:
    """lst is the head node; p_node is the node to be inserted into the front of the list"""
    insert_node(lst, p_node, lst.next)


def add_to_tail(lst: ListHead, p_node: ListHead) -> None:
    insert_node(lst.prev, p_node, lst)


def remove_from_list(p_node: ListHead) -> None:
    """Remove the node from the list"""
    p_node.prev.next = p_node.next
    p_node.next.prev = p_node.prev


def create_lfu_cache(capacity: int) -> LfuCache:
    """Create the LfuCache: doubly linked list + hashtable"""
    assert capacity > 0
    return LfuCache(capacity)


def release_lfu_cache(cache: LfuCache) -> None:
    """
        Release the LfuCache:
        (1) Remove all ItemNodes.
        (2) Remove all LfuNodes in the lfu_list.
        (Python's garbage collector frees the memory; we just unlink the nodes as C does.)
    """
    for cur_lfu_node in for_each_entry_safe(cache.lfu_list):
        remove_from_list(cur_lfu_node.lfu_link)
        for cur_item_node in for_each_entry_safe(cur_lfu_node.list_with_same_freq):
            remove_from_list(cur_item_node.freq_link)


# TBD: a better hash function needed
def get_hash_value(key: int) -> int:
    return key


def create_lfu_node(freq: int) -> LfuNode:
    """
        Create a LfuNode, which is a node in the lfu_list.
        Each LfuNode itself has a list which contains the ItemNodes with the same access frequency.
    """
    new_lfu_node = LfuNode()
    new_lfu_node.freq = freq
    new_lfu_node.n = 0
    return new_lfu_node


def add_new_item_node(cache: LfuCache, key: int, value: int, p_lfu_node: LfuNode) -> None:
    """
        Add a new ItemNode into the LfuCache.
        (1) Insert it at the front of the list_with_same_freq where freq is 1.
        (2) Insert it at the front of its corresponding hashtable bucket.
    """
    p_item_node = ItemNode()
    p_item_node.key = key
    p_item_node.value = value
    p_item_node.freq = 1
    p_item_node.p_lfu_node = p_lfu_node

    add_to_front(p_lfu_node.list_with_same_freq, p_item_node.freq_link)
    p_lfu_node.n += 1
    assert p_lfu_node.freq == 1
    i = get_hash_value(key) % cache.capacity
    add_to_front(cache.buckets[i], p_item_node.bucket_link)
    cache.num_of_keys += 1


def update_lfu_list(lfu_list: ListHead, p_cur: ItemNode) -> None:
    """
        Increase the access frequency of p_cur by 1.
        Remove it from its current list_with_same_freq.
        Move it to the list_with_same_freq which has the frequency (old freq of p_cur + 1).
        Create a new LfuNode if needed.

        Note: the C version does not update pCur->pLfuNode here (a latent dangling pointer,
        harmless for the demo in main.c). The port keeps p_cur.p_lfu_node up to date.
    """
    p_cur_lfu_node = p_cur.p_lfu_node
    p_next_lfu_node: LfuNode | None = None
    if not is_tail_node(lfu_list, p_cur_lfu_node.lfu_link):
        p_next_lfu_node = p_cur_lfu_node.lfu_link.next.owner

    p_cur.freq += 1
    remove_from_list(p_cur.freq_link)
    p_cur_lfu_node.n -= 1
    if p_cur_lfu_node.n == 0:
        remove_from_list(p_cur_lfu_node.lfu_link)

    if p_next_lfu_node is not None and p_next_lfu_node.freq == p_cur.freq:
        add_to_front(p_next_lfu_node.list_with_same_freq, p_cur.freq_link)
        p_next_lfu_node.n += 1
        p_cur.p_lfu_node = p_next_lfu_node
    else:
        new_lfu_node = create_lfu_node(p_cur.freq)
        add_to_front(new_lfu_node.list_with_same_freq, p_cur.freq_link)
        new_lfu_node.n += 1
        p_cur.p_lfu_node = new_lfu_node
        if p_next_lfu_node is not None:
            insert_node(p_next_lfu_node.lfu_link.prev, new_lfu_node.lfu_link, p_next_lfu_node.lfu_link)
        else:
            add_to_tail(lfu_list, new_lfu_node.lfu_link)


def remove_one_key_from_cache(cache: LfuCache) -> None:
    """
        Remove one ItemNode from the cache.
        (1) Remove it from the list_with_same_freq.
        (2) Remove it from the hashtable bucket.
    """
    # the first LfuNode in lfu_list, in ascending order by frequency
    p_cur_lfu_node: LfuNode = cache.lfu_list.next.owner
    # the last item in the list with the same frequency
    p_item_node: ItemNode = p_cur_lfu_node.list_with_same_freq.prev.owner

    remove_from_list(p_item_node.bucket_link)
    remove_from_list(p_item_node.freq_link)
    p_cur_lfu_node.n -= 1
    if p_cur_lfu_node.n == 0:
        remove_from_list(p_cur_lfu_node.lfu_link)
    cache.num_of_keys -= 1


def print_lfu_cache(cache: LfuCache, info: str) -> None:
    """
        Print the lfu_list in the Lfu Cache.

        TBD: print the hashtable.
    """
    # C: __FUNCTION__ is "PrintLfuCache"
    print(f"\n\n\n--------  PrintLfuCache(): {info} -----------\n")
    for cur_lfu_node in for_each_entry_safe(cache.lfu_list):
        print(f"\t ======  freq = {cur_lfu_node.freq}, n = {cur_lfu_node.n} ====== \n")
        for cur_item_node in for_each_entry_safe(cur_lfu_node.list_with_same_freq):
            print(f"\t\t key = {cur_item_node.key}, value = {cur_item_node.value}")


def lfu_cache_put(cache: LfuCache, key: int, value: int) -> None:
    """
        Put a pair of (key, value) into the hashtable.
        If key exists, both its value and access frequency are updated.

        If the cache is full, remove one ItemNode which has the least access frequency.
        If there is a tie, remove the Tail node (least recently used) in the list_with_same_freq.

        Add new ItemNode and update the lfu_list.
    """
    index = get_hash_value(key) % cache.capacity
    for cur in for_each_entry_safe(cache.buckets[index]):
        if cur.key == key:
            cur.value = value
            update_lfu_list(cache.lfu_list, cur)
            return

    if cache.num_of_keys == cache.capacity:
        # remove one node from the cache
        remove_one_key_from_cache(cache)

    p_lfu_node: LfuNode | None = None
    if cache.num_of_keys > 0:
        p_lfu_node = cache.lfu_list.prev.owner
        if p_lfu_node.freq != 1:
            p_lfu_node = None
    # If there is no LfuNode which has the frequency 1
    if p_lfu_node is None:
        p_lfu_node = create_lfu_node(1)
        add_to_front(cache.lfu_list, p_lfu_node.lfu_link)
    add_new_item_node(cache, key, value, p_lfu_node)


def lfu_cache_get(cache: LfuCache, key: int) -> tuple[bool, int]:
    """
        If found
            update the access frequency.
            return (True, found_value)        (C: *pValue = foundValue; return 1)
        else
            return (False, 0)                 (C: return 0)
    """
    index = get_hash_value(key) % cache.capacity
    for cur in for_each_entry_safe(cache.buckets[index]):
        if cur.key == key:
            update_lfu_list(cache.lfu_list, cur)
            return True, cur.value
    return False, 0
