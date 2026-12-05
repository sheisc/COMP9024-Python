"""
    RBTree2Dot (Python port of RBTree2Dot.c).

    The C code uses node addresses (%p) as dot node IDs; here hex(id(node)) is used as a stand-in.
    Hidden nodes use small integers printed like C's %p (e.g. "0x1", "0x2").
"""
import os
import sys
from typing import Optional, TextIO

from red_black_tree import RBTree, RBTreeNode, RED, rb_tree_get_root, rb_tree_black_height

_hidden_node_id = 0


def _ptr(obj) -> str:
    return hex(id(obj))


def _print_rb_tree_in_dot(dot_file: TextIO, root: Optional[RBTreeNode]) -> None:
    global _hidden_node_id

    if root:
        if root.color == RED:
            dot_file.write(f"\"{_ptr(root)}\" [color=orangered] [style=filled] "
                           f"[label=\"{root.k}_H={rb_tree_black_height(root)}\"] \n")
        else:
            dot_file.write(f"\"{_ptr(root)}\" [color=grey] [style=filled] "
                           f"[label=\"{root.k}_H={rb_tree_black_height(root)}\"] \n")
        if not root.left and not root.right:
            return
        if root.left:
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_ptr(root.left)}\"}} [label=\"L\"]\n")
        else:
            _hidden_node_id += 1
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_hidden_node_id:#x}\"}} [label=\"L\"] [style=invis]\n")
            dot_file.write(f"\"{_hidden_node_id:#x}\" [style=invis]\n")
        if root.right:
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_ptr(root.right)}\"}} [label=\"R\"]\n")
        else:
            _hidden_node_id += 1
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_hidden_node_id:#x}\"}} [label=\"R\"] [style=invis]\n")
            dot_file.write(f"\"{_hidden_node_id:#x}\" [style=invis]\n")

        _print_rb_tree_in_dot(dot_file, root.left)
        _print_rb_tree_in_dot(dot_file, root.right)


def red_black_tree2dot(p_rb_tree: RBTree, file_path: str, graph_name: str, display_visited: int) -> None:
    """Convert a red-black tree to a dot file"""
    global _hidden_node_id
    root = rb_tree_get_root(p_rb_tree)
    _hidden_node_id = 0
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")
        _print_rb_tree_in_dot(dot_file, root)
        dot_file.write("}\n")


def rb_tree_gen_one_image(p_rb_tree: RBTree, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    red_black_tree2dot(p_rb_tree, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)
