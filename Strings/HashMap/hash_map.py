"""
A HashMap with separate chaining (Python port of src/HashMap.c and src/HashMap.h).

Both keys and values are strings.
"""
from __future__ import annotations

import os
from typing import Optional

HashMapKeyTy = str
HashMapValueTy = str

BUCKET_COUNT = 2

LOAD_FACTOR_THRESHOLD = 0.75


class BucketEntry:
    def __init__(self, key: HashMapKeyTy, value: HashMapValueTy) -> None:
        self.key: HashMapKeyTy = key
        self.value: HashMapValueTy = value
        self.next: Optional[BucketEntry] = None


class HashMap:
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
        # the number of slots/buckets in the HashMap
        self.capacity: int = 0
        # the number of key-value pairs in the HashMap
        self.n: int = 0


########################## Both key and value are strings ##########################

# Python strings are immutable, so "copying" a key/value simply shares the object.
def copy_key(key: HashMapKeyTy) -> HashMapKeyTy:
    return key


def copy_value(value: HashMapValueTy) -> HashMapValueTy:
    return value


def is_equal(k1: HashMapKeyTy, k2: HashMapKeyTy) -> bool:
    return k1 == k2


def key_to_string(key: HashMapKeyTy) -> str:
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


def create_bucket_entry(key: HashMapKeyTy, value: HashMapValueTy) -> BucketEntry:
    # Copy key and value.
    return BucketEntry(copy_key(key), copy_value(value))


def create_hash_map() -> HashMap:
    p_map = HashMap()
    p_map.buckets = [None] * BUCKET_COUNT
    p_map.capacity = BUCKET_COUNT
    p_map.n = 0
    return p_map


def hash_map_resize(p_map: HashMap) -> None:
    new_capacity = p_map.capacity * 2
    assert new_capacity > p_map.capacity
    new_buckets: list[Optional[BucketEntry]] = [None] * new_capacity

    # move the existing bucket entries
    for i in range(p_map.capacity):
        current = p_map.buckets[i]
        while current is not None:
            tmp = current
            # rehash the element into a larger table.
            index = get_hash(tmp.key) % new_capacity
            current = current.next
            # insert the BucketEntry at the head of the linked list pointed to by newBuckets[index]
            tmp.next = new_buckets[index]
            new_buckets[index] = tmp
    # resize (the old buckets are reclaimed by the garbage collector)
    p_map.buckets = new_buckets
    p_map.capacity = new_capacity


def hash_map_load_factor(p_map: HashMap) -> float:
    assert p_map.capacity > 0
    return p_map.n / p_map.capacity


def hash_map_put(p_map: HashMap, key: HashMapKeyTy, value: HashMapValueTy) -> None:
    """insert or update a key-value pair in a HashMap"""
    index = get_hash(key) % p_map.capacity
    current = p_map.buckets[index]

    # Update the value if its key already exists
    while current is not None:
        if is_equal(current.key, key):
            current.value = copy_value(value)
            return
        current = current.next

    # Add a key-value pair
    p_entry = create_bucket_entry(key, value)
    # add the entry at the front of the bucket
    p_entry.next = p_map.buckets[index]
    p_map.buckets[index] = p_entry
    # increase the number of key-value pairs
    p_map.n += 1

    # Test whether we need to resize the HashMap for better performance
    if hash_map_load_factor(p_map) >= LOAD_FACTOR_THRESHOLD:
        hash_map_resize(p_map)


def hash_map_get(p_map: HashMap, key: HashMapKeyTy) -> Optional[HashMapValueTy]:
    """get the value associated with a key"""
    index = get_hash(key) % p_map.capacity
    current = p_map.buckets[index]

    while current is not None:
        if is_equal(current.key, key):
            return current.value
        current = current.next
    # Not found
    return None


def hash_map_delete(p_map: HashMap, key: HashMapKeyTy) -> None:
    """delete a key-value pair"""
    index = get_hash(key) % p_map.capacity
    current = p_map.buckets[index]
    prev = None

    while current is not None:
        if is_equal(current.key, key):
            if prev is not None:
                # current is not the first element
                prev.next = current.next
            else:
                # current is the first element
                p_map.buckets[index] = current.next
            # decrease the number of key-value pairs
            p_map.n -= 1
            return
        prev = current
        current = current.next


def release_hash_map(p_map: HashMap) -> None:
    # Memory is managed by Python's garbage collector; we just drop the references.
    p_map.buckets = []
    p_map.capacity = 0
    p_map.n = 0

############################## HashMap2Dot ##########################################


def gen_one_image(p_map: HashMap, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    hash_map_to_dot(p_map, dot_file_name, graph_name)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def hash_map_to_dot(p_map: HashMap, file_path: str, graph_name: str) -> None:
    """
    digraph OurHashMap {
    "HashMap_c=8_n=3"
    "HashMap_c=8_n=3" -> {"ear"} [label="0"]
    "HashMap_c=8_n=3" -> {"apply"} [label="6"]
    "apply" -> {"ape"}
    }
    """
    assert p_map
    with open(file_path, "w") as dot_file:
        edge_connector_str = "->"
        dot_file.write(f"digraph {graph_name} {{\n")
        # Node for the whole HashMap
        dot_file.write(f'"HashMap_c={p_map.capacity}_n={p_map.n}"\n')
        for i in range(p_map.capacity):
            head = p_map.buckets[i]
            if head:
                dot_file.write(f'"HashMap_c={p_map.capacity}_n={p_map.n}" {edge_connector_str} '
                               f'{{"{key_to_string(head.key)}"}} [label="{i}"]\n')
                current = head
                nxt = head.next
                while nxt:
                    dot_file.write(f'"{key_to_string(current.key)}" {edge_connector_str} '
                                   f'{{"{key_to_string(nxt.key)}"}}\n')
                    current = nxt
                    nxt = current.next
        dot_file.write("}\n")
