"""
    Array2Dot (for visualizing the algorithm)

    Python port of src/Array2Dot.c in RadixSort: draws one row per digit bucket.
"""
from __future__ import annotations

import os
from typing import TYPE_CHECKING, TextIO

if TYPE_CHECKING:
    from radix_sort import RadixInfo

FILE_NAME_LEN = 255


def print_html_table(dot_file: TextIO, radix_info: RadixInfo) -> None:
    from radix_sort import DEFAULT_RADIX
    dot_file.write("<table border=\"0\" cellborder=\"1\" cellspacing=\"0\" cellpadding=\"0\"> \n")
    for r in range(DEFAULT_RADIX):
        dot_file.write("<tr> \n")
        # radix
        dot_file.write(f"<td width=\"50\" height=\"50\" bgcolor=\"green\">r={r}</td> \n")
        # put elements with the same radix in the same row
        for c in range(radix_info.arr[r].count):
            dot_file.write(f"<td width=\"50\" height=\"50\" bgcolor=\"white\">{radix_info.arr[r].elements[c]}</td> \n")
        dot_file.write("</tr> \n")
    dot_file.write("</table> \n")


def array2dot(file_path: str, graph_name: str, radix_arr: RadixInfo) -> None:
    """
    Dot Files
    """
    try:
        dot_file = open(file_path, "w")
    except OSError:
        return
    with dot_file:
        dot_file.write(f"digraph {graph_name} {{ \n")
        dot_file.write("Array [shape=none, margin=0, label=< \n")

        print_html_table(dot_file, radix_arr)

        dot_file.write("  >]; \n")
        dot_file.write("} \n")


def array_gen_one_image(graph_name: str, file_name: str, seq_no: int, radix_arr: RadixInfo) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    array2dot(dot_file_name, graph_name, radix_arr)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
