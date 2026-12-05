"""
    Array2Dot (for visualizing the algorithm)

    Python port of src/Array2Dot.c.
    A Python list of ints plays the role of the C array (ArrayElementTy *arr).
"""
import os
from typing import TextIO

ROWS = 1

FILE_NAME_LEN = 255


def print_html_table(dot_file: TextIO, arr: list[int], n: int, left: int, right: int, index: int) -> None:
    """
    For the n elements arr[0],  ...,  arr[n-1]:

    Highlight the elements arr[left], arr[left+1], ..., arr[right]

    Highlight a special element arr[index]
    """
    dot_file.write("<table border=\"0\" cellborder=\"1\" cellspacing=\"0\" cellpadding=\"0\"> \n")
    for r in range(ROWS):
        dot_file.write("<tr> \n")
        for c in range(n):
            if c == index:
                dot_file.write(f"<td width=\"80\" height=\"80\" bgcolor=\"green\">[{c}]={arr[c]}</td> \n")
            elif left <= c <= right:
                dot_file.write(f"<td width=\"80\" height=\"80\" bgcolor=\"yellow\">[{c}]={arr[c]}</td> \n")
            else:
                dot_file.write(f"<td width=\"80\" height=\"80\" bgcolor=\"white\">[{c}]={arr[c]}</td> \n")
        dot_file.write("</tr> \n")
    dot_file.write("</table> \n")


def array2dot(file_path: str, graph_name: str, arr: list[int], n: int, left: int, right: int, index: int) -> None:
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

        print_html_table(dot_file, arr, n, left, right, index)

        dot_file.write("  >]; \n")
        dot_file.write("} \n")


def array_gen_one_image(graph_name: str, file_name: str, seq_no: int,
                        arr: list[int], n: int, left: int, right: int, index: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    array2dot(dot_file_name, graph_name, arr, n, left, right, index)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
