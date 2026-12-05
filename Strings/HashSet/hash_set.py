"""
A HashSet with separate chaining (Python port of src/HashSet.c and src/HashSet.h).

Keys are strings.
"""
from __future__ import annotations

import os
from typing import Optional

HashSetKeyTy = str

BUCKET_COUNT = 2

LOAD_FACTOR_THRESHOLD = 0.75


class BucketEntry:
    def __init__(self, key: HashSetKeyTy) -> None:
        self.key: HashSetKeyTy = key
        self.next: Optional[BucketEntry] = None


class HashSet:
    """
                             ------------------------
                                buckets[capacity-1]    ---->  BucketEntry  ----> ....   ---> BucketEntry
                                buckets[capacity-2]
                                     ...
            buckets   ---->     buckets[0]             ---->  BucketEntry  ----> ....   ---> BucketEntry
                             ------------------------
                                  Array of references
    """

    def __init__(self) -> None:
        self.buckets: list[Optional[BucketEntry]] = []
        # the number of slots/buckets in the HashSet
        self.capacity: int = 0
        # the number of keys in the HashSet
        self.n: int = 0


################################### key strings ###################################

# Python strings are immutable, so "copying" a key simply shares the object.
def copy_key(key: HashSetKeyTy) -> HashSetKeyTy:
    return key


def is_equal(k1: HashSetKeyTy, k2: HashSetKeyTy) -> bool:
    return k1 == k2


def key_to_string(key: HashSetKeyTy) -> str:
    return key


def get_hash(key: str) -> int:
    """
    For more about hash functions, please refer to

        https://cseweb.ucsd.edu/~kube/cls/100/Lectures/lec16/lec16.html
    """
    total = 0
    for ch in key.encode():
        total += ch
    # unsigned int in C
    return total & 0xFFFFFFFF

####################################################################################


def create_bucket_entry(key: HashSetKeyTy) -> BucketEntry:
    # Copy key.
    return BucketEntry(copy_key(key))


def create_hash_set() -> HashSet:
    p_set = HashSet()
    p_set.buckets = [None] * BUCKET_COUNT
    p_set.capacity = BUCKET_COUNT
    p_set.n = 0
    return p_set


def hash_set_resize(p_set: HashSet) -> None:
    new_capacity = p_set.capacity * 2
    assert new_capacity > p_set.capacity
    new_buckets: list[Optional[BucketEntry]] = [None] * new_capacity

    # move the existing bucket entries
    for i in range(p_set.capacity):
        current = p_set.buckets[i]
        while current is not None:
            tmp = current
            # rehash the element into a larger table.
            index = get_hash(tmp.key) % new_capacity
            current = current.next
            # insert the BucketEntry at the head of the linked list pointed to by newBuckets[index]
            tmp.next = new_buckets[index]
            new_buckets[index] = tmp
    # resize (the old buckets are reclaimed by the garbage collector)
    p_set.buckets = new_buckets
    p_set.capacity = new_capacity


def hash_set_load_factor(p_set: HashSet) -> float:
    assert p_set.capacity > 0
    return p_set.n / p_set.capacity


def hash_set_insert(p_set: HashSet, key: HashSetKeyTy) -> None:
    """insert a key in a HashSet"""
    index = get_hash(key) % p_set.capacity
    current = p_set.buckets[index]

    while current is not None:
        # Do nothing if the key exists
        if is_equal(current.key, key):
            return
        current = current.next

    # Add a key
    p_entry = create_bucket_entry(key)
    # add the entry at the front of the bucket
    p_entry.next = p_set.buckets[index]
    p_set.buckets[index] = p_entry
    # increase the number of keys
    p_set.n += 1

    # Test whether we need to resize the HashSet for better performance
    if hash_set_load_factor(p_set) >= LOAD_FACTOR_THRESHOLD:
        hash_set_resize(p_set)


def hash_set_contains(p_set: HashSet, key: HashSetKeyTy) -> bool:
    """test whether the HashSet contains the key"""
    index = get_hash(key) % p_set.capacity
    current = p_set.buckets[index]

    while current is not None:
        if is_equal(current.key, key):
            return True
        current = current.next
    # Not found
    return False


def hash_set_delete(p_set: HashSet, key: HashSetKeyTy) -> None:
    """delete a key"""
    index = get_hash(key) % p_set.capacity
    current = p_set.buckets[index]
    prev = None

    while current is not None:
        if is_equal(current.key, key):
            if prev is not None:
                # current is not the first element
                prev.next = current.next
            else:
                # current is the first element
                p_set.buckets[index] = current.next
            # decrease the number of keys
            p_set.n -= 1
            return
        prev = current
        current = current.next


def release_hash_set(p_set: HashSet) -> None:
    # Memory is managed by Python's garbage collector; we just drop the references.
    p_set.buckets = []
    p_set.capacity = 0
    p_set.n = 0

############################## HashSet2Dot ##########################################


def gen_one_image(p_set: HashSet, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    hash_set_to_dot(p_set, dot_file_name, graph_name)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def hash_set_to_dot(p_set: HashSet, file_path: str, graph_name: str) -> None:
    """
    digraph OurHashSet {
    "HashSet_c=8_n=3"
    "HashSet_c=8_n=3" -> {"ear"} [label="0"]
    "HashSet_c=8_n=3" -> {"apply"} [label="6"]
    "apply" -> {"ape"}
    }
    """
    assert p_set
    with open(file_path, "w") as dot_file:
        edge_connector_str = "->"
        dot_file.write(f"digraph {graph_name} {{\n")
        # Node for the whole HashSet
        dot_file.write(f'"HashSet_c={p_set.capacity}_n={p_set.n}"\n')
        for i in range(p_set.capacity):
            head = p_set.buckets[i]
            if head:
                dot_file.write(f'"HashSet_c={p_set.capacity}_n={p_set.n}" {edge_connector_str} '
                               f'{{"{key_to_string(head.key)}"}} [label="{i}"]\n')
                current = head
                nxt = head.next
                while nxt:
                    dot_file.write(f'"{key_to_string(current.key)}" {edge_connector_str} '
                                   f'{{"{key_to_string(nxt.key)}"}}\n')
                    current = nxt
                    nxt = current.next
        dot_file.write("}\n")
