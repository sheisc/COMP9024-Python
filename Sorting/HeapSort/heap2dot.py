"""
    Heap2Dot (Python port of src/Heap2Dot.c)

    The C version names each node by the address of the array element (ptr + i, printed with %p).
    Python lists don't expose element addresses, so we emulate them as id(ptr) + i * 8
    (8 == sizeof(long)), formatted as a hex string like "0x7f...".
"""
import os
from typing import TextIO

FILE_NAME_LEN = 255

SIZEOF_LONG = 8


def node_addr(ptr: list[int], i: int) -> str:
    # stand-in for the C pointer value (ptr + i)
    return hex(id(ptr) + i * SIZEOF_LONG)


def print_one_node(dot_file: TextIO, ptr: list[int], i: int, root: int) -> None:
    if i == root:
        dot_file.write(f"\"{node_addr(ptr, i)}\" [label=\"[{i}]={ptr[i]}\"] [color=red] \n")
    else:
        dot_file.write(f"\"{node_addr(ptr, i)}\" [label=\"[{i}]={ptr[i]}\"] \n")


def heap2dot(ptr: list[int], n: int, root: int, file_path: str, graph_name: str) -> None:
    try:
        dot_file = open(file_path, "w")
    except OSError:
        return
    with dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")

        # for i in range(n // 2):
        for i in range(n):
            left_index = 2 * i + 1
            right_index = 2 * i + 2

            print_one_node(dot_file, ptr, i, root)

            if left_index < n:
                dot_file.write(f"\"{node_addr(ptr, i)}\" -> {{\"{node_addr(ptr, left_index)}\"}} [label=\"L\"]\n")

            if right_index < n:
                dot_file.write(f"\"{node_addr(ptr, i)}\" -> {{\"{node_addr(ptr, right_index)}\"}} [label=\"R\"]\n")

        dot_file.write("}\n")


def heap_gen_one_image(graph_name: str, file_name: str, seq_no: int, arr: list[int], n: int, root: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    heap2dot(arr, n, root, dot_file_name, graph_name)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
