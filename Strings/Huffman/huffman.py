"""
Huffman coding (Python port of src/Huffman.c and src/Huffman.h).

As in the C code, all the tree nodes live in one array (pHuffmanInfo->nodes).
A C pointer to a node (struct BiTreeNode *) is represented here by its index in that array,
and copying a struct (pNode[j + 1] = pNode[j]) is emulated by copying the node's fields.
"""
from __future__ import annotations

import copy
import os
from typing import Optional, TextIO

# ASCII table
SIZE_OF_ALPHABET = 256

#
INTERNAL_NODE_CHARVAL = SIZE_OF_ALPHABET + 1

#
ILLEGAL_HUFFMAN_CODE = -1

# when the text is "aaaa", only one kind of character
SPECIAL_CASE_ENCODED_CHAR = '0'

# Size of a node in the C version, used to emulate node addresses in the generated dot files
SIZEOF_BI_TREE_NODE = 40


class NodeValue:
    def __init__(self) -> None:
        self.frequency: int = 0
        self.char_value: int = 0


class BiTreeNode:
    def __init__(self) -> None:
        """
        The value of a binary tree node:

        1. an integer for representing the node's value (e.g., 300),

        2. a C string for representing its node name
        """
        self.value = NodeValue()
        # left subtree (index into HuffmanInfo.nodes, None for NULL)
        self.left_child: Optional[int] = None
        # right subtree
        self.right_child: Optional[int] = None
        # whether this node has been visited
        self.visited: bool = False
        # Whether it is a root node
        self.is_root: bool = False


class HuffmanInfo:
    def __init__(self) -> None:
        """
        Huffman tree is a full binary tree, with (numOfLeaves + numOfInternalNodes) nodes

        nodes is an array of binary tree nodes.
        """
        self.nodes: list[BiTreeNode] = []
        # the number of leaves
        self.num_of_leaves: int = 0
        # the number of internal nodes
        self.num_of_internal_nodes: int = 0
        # current number of nodes, for visualizing the algorithm
        self.n: int = 0
        """
        For a charater with the value charVal,

        convertTable[charVal] is its string representation in Huffman encoding.
        """
        self.convert_table: list[str] = [""] * SIZE_OF_ALPHABET


img_count = 0


def init_binary_tree_node(info: HuffmanInfo, p_node: int,
                          char_value: int,
                          frequency: int,
                          node_name: Optional[str],
                          left: Optional[int],
                          right: Optional[int]) -> None:
    node = BiTreeNode()     # memset(pNode, 0, sizeof(*pNode));
    node.value.char_value = char_value
    node.value.frequency = frequency
    node.left_child = left
    node.right_child = right
    # for visualizing the algorithm
    node.visited = False
    node.is_root = True
    info.nodes[p_node] = node
    if left is not None:
        info.nodes[left].is_root = False

    if right is not None:
        info.nodes[right].is_root = False


def get_huffman_tree(info: Optional[HuffmanInfo]) -> Optional[int]:
    if info:
        n = info.num_of_internal_nodes + info.num_of_leaves
        return n - 1
    else:
        return None


def insertion_sort(nodes: list[BiTreeNode], base: int, num_of_sorted: int, n: int) -> None:
    """
    There are n elements in pNode[0 .. n-1],   (pNode == &nodes[base])
    the first nSorted elements pNode[0 .. nSorted-1] are sorted.
    """
    for i in range(num_of_sorted, n):
        node = copy.deepcopy(nodes[base + i])

        j = i - 1

        while j >= 0 and nodes[base + j].value.frequency > node.value.frequency:
            nodes[base + j + 1] = copy.deepcopy(nodes[base + j])
            j = j - 1

        nodes[base + j + 1] = node


def build_huffman_tree(info: HuffmanInfo) -> int:
    """
    When the text is "aaaa",
    the root node of a Huffman tree is not a node with the INTERNAL_NODE_CHARVAL
    """
    global img_count
    node_count = info.num_of_leaves
    p_node = 0
    nodes = info.nodes

    insertion_sort(nodes, p_node, 1, node_count)
    while node_count > 1:
        gen_one_image(info, "Huffman", "images/Huffman", img_count, "")
        img_count += 1

        total = nodes[p_node].value.frequency + nodes[p_node + 1].value.frequency
        # pNode[nodeCount] is used as an internal node
        init_binary_tree_node(info, p_node + node_count, INTERNAL_NODE_CHARVAL, total, None,
                              p_node, p_node + 1)
        # skip the first two nodes
        p_node += 2
        # Two leaf nodes removed, but one internal node added
        node_count -= 1
        #
        info.n += 1

        gen_one_image(info, "Huffman", "images/Huffman", img_count, "")
        img_count += 1

        # The first (nodeCount-1) elements are sorted
        insertion_sort(nodes, p_node, node_count - 1, node_count)

    gen_one_image(info, "Huffman", "images/Huffman", img_count, "")
    img_count += 1

    return p_node


def is_leaf_node(info: HuffmanInfo, root: Optional[int]) -> bool:
    if root is not None:
        node = info.nodes[root]
        return node.left_child is None and node.right_child is None
    else:
        return False


def generate_convert_table(info: HuffmanInfo, root: Optional[int], depth: int,
                           trace: list[str], convert_table: list[str]) -> None:
    if root is not None:
        node = info.nodes[root]
        if node.left_child is None and node.right_child is None:
            # leaf node
            char_val = node.value.char_value
            convert_table[char_val] = "".join(trace[:depth])
        else:
            trace[depth] = '0'
            generate_convert_table(info, node.left_child, depth + 1, trace, convert_table)

            trace[depth] = '1'
            generate_convert_table(info, node.right_child, depth + 1, trace, convert_table)


def decode_one_char(info: HuffmanInfo, root: int, encoded_str: str, pos: int) -> tuple[int, int]:
    """
    Assume encodedStr is legal.

    Returns (decoded char value or ILLEGAL_HUFFMAN_CODE, new position in encodedStr).
    (In C, the position is advanced through 'char **pEncodedStr'.)
    """
    assert root is not None
    # Special case: "aaaa"
    if info.num_of_leaves == 1:
        if pos < len(encoded_str) and encoded_str[pos] == SPECIAL_CASE_ENCODED_CHAR:
            pos += 1
            return info.nodes[root].value.char_value, pos
        else:
            return ILLEGAL_HUFFMAN_CODE, pos
    cur_node = root
    while not is_leaf_node(info, cur_node) and pos < len(encoded_str):
        ch = encoded_str[pos]
        if ch == '0':
            cur_node = info.nodes[cur_node].left_child
        else:
            assert ch == '1'
            cur_node = info.nodes[cur_node].right_child
        # points to the next encoded char
        pos += 1
    if is_leaf_node(info, cur_node):
        return info.nodes[cur_node].value.char_value, pos
    else:
        return ILLEGAL_HUFFMAN_CODE, pos


def huffman_decode(info: HuffmanInfo, encoded_str: str) -> str:
    n = len(encoded_str)
    assert n > 0
    decoded: list[str] = []

    root = get_huffman_tree(info)
    pos = 0
    while pos < n:
        ch, pos = decode_one_char(info, root, encoded_str, pos)
        if ch != ILLEGAL_HUFFMAN_CODE:
            decoded.append(chr(ch))
        else:
            break
    return "".join(decoded)


def huffman_encode(info: HuffmanInfo, text: str) -> str:
    n = len(text)
    assert n > 0
    encoded: list[str] = []
    for ch in text:
        encoded.append(info.convert_table[ord(ch)])
    return "".join(encoded)


def print_convert_table(info: HuffmanInfo) -> None:
    for char_value in range(SIZE_OF_ALPHABET):
        if info.convert_table[char_value] != "":
            print(f"'{chr(char_value)}': {info.convert_table[char_value]}")


def create_huffman_info_from_text(text: str) -> HuffmanInfo:
    n = len(text)
    assert n > 0

    num_of_leaves = 0
    frequencies = [0] * SIZE_OF_ALPHABET

    for i in range(n):
        val = ord(text[i])
        if frequencies[val] == 0:
            num_of_leaves += 1
        frequencies[val] += 1

    num_of_internal_nodes = num_of_leaves - 1

    info = HuffmanInfo()
    info.nodes = [BiTreeNode() for _ in range(num_of_leaves + num_of_internal_nodes)]
    info.num_of_leaves = num_of_leaves
    info.n = num_of_leaves
    info.num_of_internal_nodes = num_of_internal_nodes

    # Init the leaf nodes
    k = 0
    for char_value in range(SIZE_OF_ALPHABET):
        if frequencies[char_value] > 0:
            init_binary_tree_node(info, k, char_value, frequencies[char_value], None, None, None)
            k += 1

    build_huffman_tree(info)
    root = get_huffman_tree(info)

    trace = [''] * SIZE_OF_ALPHABET

    generate_convert_table(info, root, 0, trace, info.convert_table)
    # When the text is like "aaaa", only one kind of character in the text
    if info.num_of_leaves == 1:
        info.convert_table[ord(text[0])] = SPECIAL_CASE_ENCODED_CHAR
    print_convert_table(info)

    return info


def release_huffman_info(info: Optional[HuffmanInfo]) -> None:
    # Memory is managed by Python's garbage collector.
    if info:
        info.nodes = []

####################  For visualizing the algorithm ###################################


def gen_one_image(info: HuffmanInfo, graph_name: str, file_name: str, seq_no: int, comments: str) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    huffman_info_to_dot(info, dot_file_name, graph_name, True, comments)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


hidden_node_id = 0


def node_addr(info: HuffmanInfo, index: int) -> str:
    """Emulate the C pointer value &nodes[index] (printed with %p) using id()."""
    return hex(id(info.nodes) + index * SIZEOF_BI_TREE_NODE)


def print_binary_tree_in_dot(dot_file: TextIO, info: HuffmanInfo, root: Optional[int]) -> None:
    global hidden_node_id
    if root is not None:
        node = info.nodes[root]
        addr = node_addr(info, root)
        # node
        if node.value.char_value != INTERNAL_NODE_CHARVAL:
            dot_file.write(f"\"{addr}\"  [label=\"'{chr(node.value.char_value)}'_{node.value.frequency}\"] \n")
        else:
            dot_file.write(f"\"{addr}\"  [label=\"{node.value.frequency}\"] \n")

        if node.left_child is None and node.right_child is None:
            return
        # left edge
        if node.left_child is not None:
            dot_file.write(f"\"{addr}\" -> {{\"{node_addr(info, node.left_child)}\"}} [label=\"0\"]\n")
        else:
            hidden_node_id += 1
            dot_file.write(f"\"{addr}\" -> {{\"{hidden_node_id:#x}\"}} [label=\"0\"] [style=invis]\n")
            dot_file.write(f"\"{hidden_node_id:#x}\" [style=invis]\n")
        # right edge
        if node.right_child is not None:
            dot_file.write(f"\"{addr}\" -> {{\"{node_addr(info, node.right_child)}\"}} [label=\"1\"]\n")
        else:
            hidden_node_id += 1
            dot_file.write(f"\"{addr}\" -> {{\"{hidden_node_id:#x}\"}} [label=\"1\"] [style=invis]\n")
            dot_file.write(f"\"{hidden_node_id:#x}\" [style=invis]\n")

        print_binary_tree_in_dot(dot_file, info, node.left_child)
        print_binary_tree_in_dot(dot_file, info, node.right_child)


def huffman_info_to_dot(info: HuffmanInfo,
                        file_path: str,
                        graph_name: str,
                        display_visited: bool,
                        comments: str) -> None:
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")

        for i in range(info.n):
            if info.nodes[i].is_root:
                print_binary_tree_in_dot(dot_file, info, i)

        dot_file.write("}\n")
