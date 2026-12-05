"""
    BTree2Dot (Python port of BTree2Dot.h / BTree2Dot.c): 2-3-4 Tree to dot
"""
import os
import sys
from typing import Optional

from btree import BTreeNode, get_number_of_children, get_btree_node_name
from queue_ import create_queue, release_queue, queue_enqueue, queue_dequeue, queue_is_empty


def btree_gen_one_image(root: Optional[BTreeNode], graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    btree2dot(root, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


def btree2dot(root: Optional[BTreeNode], file_path: str, graph_name: str, display_visited: int) -> None:
    """Convert a B-tree to a dot file"""
    with open(file_path, "w") as dot_file:
        edge_connector_str = "->"
        dot_file.write(f"digraph {graph_name} {{\n")

        p_queue = create_queue()

        if root:
            queue_enqueue(p_queue, root)
            while not queue_is_empty(p_queue):
                cur_node = queue_dequeue(p_queue)

                nc = get_number_of_children(cur_node)
                node_name = get_btree_node_name(cur_node)
                for i in range(nc):
                    if cur_node.children[i]:
                        child_name = get_btree_node_name(cur_node.children[i])
                        dot_file.write(f"\"{node_name}\" {edge_connector_str} {{\"{child_name}\"}} \n")
                        queue_enqueue(p_queue, cur_node.children[i])
                visited_shape = ""
                # (As in the C code, the root's 'visited' field is tested here.)
                if root.visited:
                    visited_shape = "[shape=box]"
                dot_file.write(f"\"{node_name}\" {visited_shape}\n")
        release_queue(p_queue)
        dot_file.write("}\n")
