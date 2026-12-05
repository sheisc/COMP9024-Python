"""
    RBTree2Dot (Python port of RBTree2Dot.h / RBTree2Dot.c).

    The C code uses node addresses (%p) as dot node IDs; here hex(id(node)) is used as a stand-in.
    Hidden nodes use small integers printed like C's %p (e.g. "0x1", "0x2").
"""
import os
import sys
from typing import TextIO

from red_black_tree import RBTreeNodePtr, RED
from queue_ import create_queue, release_queue, queue_enqueue, queue_dequeue, queue_is_empty

_hidden_node_id = 0


def _ptr(obj) -> str:
    return hex(id(obj))


def rb_tree_gen_one_image(root: RBTreeNodePtr, graph_name: str, file_name: str, seq_no: int,
                          comment: str, node_key: int) -> None:
    global _hidden_node_id
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    _hidden_node_id = 0
    red_black_tree2dot(root, dot_file_name, graph_name, 1, comment, node_key)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


def _display_visited(dot_file: TextIO, root: RBTreeNodePtr) -> None:
    if root:
        visited_shape = ""
        if root.visited:
            visited_shape = "[shape=box]"

        if root.color == RED:
            dot_file.write(f"\"{_ptr(root)}\" [label=\"{root.value.num_val}\"] "
                           f"[color=orangered] [style=filled] {visited_shape}\n")
        else:
            dot_file.write(f"\"{_ptr(root)}\" [label=\"{root.value.num_val}\"] "
                           f"[color=grey] [style=filled] {visited_shape}\n")

        _display_visited(dot_file, root.left)
        _display_visited(dot_file, root.right)


def red_black_tree2dot(root: RBTreeNodePtr, file_path: str, graph_name: str,
                       display_visited: int, comment: str, node_key: int) -> None:
    """Convert a red-black tree to a dot file"""
    global _hidden_node_id
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")

        p_queue = create_queue()

        if root:
            queue_enqueue(p_queue, root)
            while not queue_is_empty(p_queue):
                cur_node = queue_dequeue(p_queue)
                if not cur_node.left and not cur_node.right:
                    continue
                # edges
                if cur_node.left:
                    dot_file.write(f"\"{_ptr(cur_node)}\" -> {{\"{_ptr(cur_node.left)}\"}} [label=\"L\"]\n")
                    queue_enqueue(p_queue, cur_node.left)
                else:
                    _hidden_node_id += 1
                    dot_file.write(f"\"{_ptr(cur_node)}\" -> {{\"{_hidden_node_id:#x}\"}}  "
                                   f"[label=\"L\"] [style=invis]\n")
                    dot_file.write(f"\"{_hidden_node_id:#x}\" [style=invis]\n")

                if cur_node.right:
                    dot_file.write(f"\"{_ptr(cur_node)}\" -> {{\"{_ptr(cur_node.right)}\"}}  [label=\"R\"]\n")
                    queue_enqueue(p_queue, cur_node.right)
                else:
                    _hidden_node_id += 1
                    dot_file.write(f"\"{_ptr(cur_node)}\" -> {{\"{_hidden_node_id:#x}\"}}  "
                                   f"[label=\"R\"] [style=invis]\n")
                    dot_file.write(f"\"{_hidden_node_id:#x}\" [style=invis]\n")
        release_queue(p_queue)
        # nodes
        _display_visited(dot_file, root)
        dot_file.write(f"\nlabel=\"\n\n{comment}: node {node_key}\"\n")
        dot_file.write("}\n")
