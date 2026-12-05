"""
Trie (Python port of src/Trie.c and src/Trie.h).
"""
from __future__ import annotations

import os
from typing import Optional, TextIO

ValueType = str

# from '0' to 'z'
# (from 48  to  122)
ALPHABET_SIZE = 75
FIRST_CHAR = '0'


class TrieNode:
    def __init__(self) -> None:
        # Test whether it represents the last char in a key?
        self.word_end: bool = False
        # value for a key when wordEnd == 1
        self.value: Optional[ValueType] = None
        # from '0' to 'z' in ASCII table
        self.kids: list[Optional[TrieNode]] = [None] * ALPHABET_SIZE


Trie = TrieNode

####################################### String ################################################


def copy_value(value: ValueType) -> ValueType:
    # Python strings are immutable, so no real copy is needed.
    return value

#######################################   Trie ################################################


def release_trie(t: Optional[Trie]) -> None:
    # Memory is managed by Python's garbage collector; we just drop the references.
    if t is not None:
        for i in range(ALPHABET_SIZE):
            release_trie(t.kids[i])
            t.kids[i] = None
        t.value = None


def create_trie_node() -> Trie:
    """
    Create a Trie node
    """
    p_node = TrieNode()
    p_node.word_end = False
    p_node.value = None
    return p_node


# #if 0
# def create_trie() -> Optional[Trie]:
#     return None
#
# def trie_insert(t: Optional[Trie], key: str, value: ValueType) -> Trie:
#     """
#     Insert (recursive version)
#     """
#     if t is None:
#         t = create_trie_node()
#     if key == "":
#         t.word_end = True
#         t.value = copy_value(value)
#     else:
#         i = ord(key[0]) - ord(FIRST_CHAR)
#         assert 0 <= i < ALPHABET_SIZE
#         t.kids[i] = trie_insert(t.kids[i], key[1:], value)
#     return t
# #endif


def create_trie() -> Trie:
    # Create a trie node, representing the special string prefix "", an empty string
    return create_trie_node()


def trie_insert(t: Trie, key: str, value: ValueType) -> Trie:
    """
    Insert
    """
    assert t
    cur_node = t
    ptr = 0
    """
        ptr ---> "ear"

        "ear" can be seen as:

                "" + "a" + "b" + "c"

        We use four nodes to represent "ear" in a Trie.
    """
    while True:
        if ptr < len(key):
            i = ord(key[ptr]) - ord(FIRST_CHAR)
            assert 0 <= i < ALPHABET_SIZE
            if cur_node.kids[i] is None:
                cur_node.kids[i] = create_trie_node()
            cur_node = cur_node.kids[i]
            ptr += 1
        else:  # the end of the string
            cur_node.word_end = True
            cur_node.value = copy_value(value)
            break
    return t


def search_key(t: Trie, key: str) -> tuple[bool, Optional[ValueType]]:
    """
    SearchKey() returns (True, value) when it finds the key in the Trie.

    SearchKey() returns (False, None) when the key doesn't exist.
    (In C, the value is stored in *pVal.)
    """
    assert t
    cur_node = t
    #
    for ch in key:
        i = ord(ch) - ord(FIRST_CHAR)
        assert 0 <= i < ALPHABET_SIZE
        if cur_node.kids[i] is None:
            return False, None
        cur_node = cur_node.kids[i]
    #
    if cur_node.word_end:
        return True, cur_node.value
    else:
        return False, None


def longest_prefix_match(t: Trie, key: str) -> tuple[bool, Optional[ValueType]]:
    """
    LongestPrefixMatch() returns (True, value) when it finds the longest prefix match in the Trie.

    LongestPrefixMatch() returns (False, None) when the key doesn't exist.
    """
    assert t
    cur_node = t

    value_found = None
    if t.word_end:
        value_found = t.value
    # Try to find the longest prefix match
    for ch in key:
        i = ord(ch) - ord(FIRST_CHAR)
        assert 0 <= i < ALPHABET_SIZE
        #
        kid = cur_node.kids[i]
        if kid is None:
            break
        elif kid.word_end:
            value_found = kid.value
        cur_node = kid
    #
    if value_found:
        return True, value_found
    else:
        return False, None

############################## Trie2Dot ########################################


def trie_gen_one_image(root: Trie, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    trie_to_dot(root, dot_file_name, graph_name)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _addr(node: TrieNode) -> str:
    # id() stands in for the node's address (%p in C)
    return hex(id(node))


def print_one_node(dot_file: TextIO, cur_node: TrieNode, ch: str) -> None:
    word_end_str = ""
    if cur_node.word_end:
        word_end_str = "[color=red]"
    #
    dot_file.write(f"\"{_addr(cur_node)}\" [label=\"{ch}\"] {word_end_str}\n")


def print_trie_in_dot(dot_file: TextIO, cur_node: Optional[TrieNode], parent: Optional[TrieNode]) -> None:
    if cur_node:
        if parent is None:
            print_one_node(dot_file, cur_node, ' ')
        for i in range(ALPHABET_SIZE):
            kid = cur_node.kids[i]
            if kid:
                print_one_node(dot_file, kid, chr(ord(FIRST_CHAR) + i))
                # Print one edge
                dot_file.write(f"\"{_addr(cur_node)}\" -> {{\"{_addr(kid)}\"}}\n")
                print_trie_in_dot(dot_file, kid, cur_node)


def trie_to_dot(root: Trie, file_path: str, graph_name: str) -> None:
    """
    digraph TrieInsert {
    "0x587a961a42a0" -> {"0x587a961a4390"}
    "0x587a961a4390" -> {"0x587a961a4480"}
    "0x587a961a4480" -> {"0x587a961a4570"}
    ...
    "0x587a961a4570" [label="r"] [color=red]
    }
    """
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")
        print_trie_in_dot(dot_file, root, None)
        dot_file.write("}\n")
