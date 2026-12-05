"""
    SplayTree2Dot (Python port of SplayTree2Dot.c).

    The C code uses node addresses (%p) as dot node IDs; here hex(id(node)) is used as a stand-in.
    Hidden nodes use small integers printed like C's %p (e.g. "0x1", "0x2").
"""
import os
from typing import TextIO

from splay_tree import SplayTreeNodePtr

# ############################# SplayTree2Dot #############################################

_hidden_node_id = 0


def _ptr(obj) -> str:
    return hex(id(obj))


def _print_splay_tree_in_dot(dot_file: TextIO, root: SplayTreeNodePtr) -> None:
    global _hidden_node_id

    if root:
        # node
        dot_file.write(f"\"{_ptr(root)}\"  [label=\"{root.k}\"] \n")

        if not root.left and not root.right:
            return
        # left edge
        if root.left:
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_ptr(root.left)}\"}} [label=\"L\"]\n")
        else:
            _hidden_node_id += 1
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_hidden_node_id:#x}\"}} [label=\"L\"] [style=invis]\n")
            dot_file.write(f"\"{_hidden_node_id:#x}\" [style=invis]\n")
        # right edge
        if root.right:
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_ptr(root.right)}\"}} [label=\"R\"]\n")
        else:
            _hidden_node_id += 1
            dot_file.write(f"\"{_ptr(root)}\" -> {{\"{_hidden_node_id:#x}\"}} [label=\"R\"] [style=invis]\n")
            dot_file.write(f"\"{_hidden_node_id:#x}\" [style=invis]\n")

        _print_splay_tree_in_dot(dot_file, root.left)
        _print_splay_tree_in_dot(dot_file, root.right)


def splay_tree2dot(root: SplayTreeNodePtr, file_path: str, graph_name: str,
                   display_visited: int, comment: str) -> None:
    """Convert a splay tree to a dot file"""
    global _hidden_node_id
    _hidden_node_id = 0
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")
        _print_splay_tree_in_dot(dot_file, root)
        dot_file.write(f"\nlabel=\"\n\n{comment}\"\n")
        dot_file.write("}\n")


def splay_tree_gen_one_image(root: SplayTreeNodePtr, graph_name: str, file_name: str,
                             seq_no: int, comment: str) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    splay_tree2dot(root, dot_file_name, graph_name, 1, comment)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
