"""Visualize a B+ tree with Graphviz. Python port of BPlusTree2Dot.c / BPlusTree2Dot.h."""
from __future__ import annotations

import os
from typing import TYPE_CHECKING, TextIO

if TYPE_CHECKING:
    from bplustree import BPlusTree, BPlusTreeNode

UNUSED_SLOT_KEY_VALUE = -1

BPlusTree_NODE_NAME_LEN = 2048


def bplustree_gen_one_image(p_bplustree: "BPlusTree", graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    bplustree_2_dot(p_bplustree, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _addr(p_node: "BPlusTreeNode") -> str:
    """A stand-in for the node's address (%p in C)."""
    return hex(id(p_node))


def _val(v) -> int:
    """(long) pNode->pChildren[i] in C: NULL is 0."""
    return 0 if v is None else v


def _get_bplustree_node_name(p_node: "BPlusTreeNode", n: int) -> str:
    """e.g., "30_60" for an internal node with keys 30 and 60 (at most n - 1 characters)"""
    buf = ""
    last_index = p_node.nk if p_node.is_leaf else (p_node.nk - 1)
    for i in range(last_index + 1):
        if p_node.keys[i] == UNUSED_SLOT_KEY_VALUE:
            continue
        if i != last_index:
            buf += f"{p_node.keys[i]}_"
        else:
            buf += f"{p_node.keys[i]}"
        if len(buf) >= n - 1:
            break
    return buf[:n - 1]


def _print_leaf_node(dot_file: TextIO, p_node: "BPlusTreeNode") -> None:
    w = dot_file.write
    w(f'"{_addr(p_node)}" [shape=box] [label=< ')

    w('<table border="0" cellborder="1" cellspacing="0" cellpadding="0"> \n')

    w("<tr> \n")
    w('<td width="30" height="30" bgcolor="white"> key </td> \n')
    for i in range(p_node.nk + 1):
        if i == p_node.nk:
            color = "green" if p_node.next else "orange"
        else:
            color = "white"
        w(f'<td width="30" height="30" bgcolor="{color}"> {p_node.keys[i]} </td> \n')
    w("</tr> \n")

    w("<tr> \n")
    w('<td width="30" height="30" bgcolor="white"> value </td> \n')
    for i in range(p_node.nk + 1):
        if i == p_node.nk:
            color = "green" if p_node.next else "orange"
        else:
            color = "gray"
        w(f'<td width="30" height="30" bgcolor="{color}"> {_val(p_node.p_children[i])} </td> \n')
    w("</tr> \n")
    w("</table> \n")
    w(">]\n")


def _print_bplustree_node_in_dot(dot_file: TextIO, p_node: "BPlusTreeNode", display_visited: int) -> None:
    if p_node:
        # edges
        for i in range(p_node.nk + 1):
            if not p_node.is_leaf and p_node.p_children[i]:
                dot_file.write(f'"{_addr(p_node)}" -> {{"{_addr(p_node.p_children[i])}"}} \n')
                _print_bplustree_node_in_dot(dot_file, p_node.p_children[i], display_visited)
        # linked list of leaf nodes ("#if 0" in the C code)
        # if p_node.is_leaf and p_node.next:
        #     dot_file.write(f'"{_addr(p_node)}" -> {{"{_addr(p_node.next)}"}} \n')

        # node
        if p_node.is_leaf:
            _print_leaf_node(dot_file, p_node)
        else:
            node_name = _get_bplustree_node_name(p_node, BPlusTree_NODE_NAME_LEN)
            dot_file.write(f'"{_addr(p_node)}" [label="{node_name}"]\n')


def bplustree_2_dot(p_bplustree: "BPlusTree", file_path: str, graph_name: str, display_visited: int) -> None:
    """Convert a BPlusTree to a dot file"""
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")

        _print_bplustree_node_in_dot(dot_file, p_bplustree.root, display_visited)

        dot_file.write("}\n")
