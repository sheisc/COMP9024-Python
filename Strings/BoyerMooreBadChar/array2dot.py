"""
Array2Dot (for visualizing the Boyer-Moore algorithm with the bad character rule).

Python port of src/Array2Dot.c.
"""
import os
from typing import TextIO

# Same value as NUM_OF_CHARS in boyer_moore.py (kept here to avoid a circular import)
NUM_OF_CHARS = 256

TD = '<td width="30" height="30" bgcolor="{}">{}</td> \n'
EMPTY_TD = '<td border="0" width="30" height="30" bgcolor="white"> </td> \n'


def _print_html_table(dot_file: TextIO,
                      last_occurrences: list[int], pattern: str, m: int, text: str, n: int,
                      index_pat: int, start_txt: int) -> None:
    w = dot_file.write
    w('<table border="0" cellborder="1" cellspacing="0" cellpadding="0"> \n')

    w("<tr> \n")
    w(TD.format("white", f"m={m}, n={n}"))
    w("</tr> \n")

    # text
    w("<tr> \n")
    w(TD.format("white", "index i"))
    for i in range(n):
        w(TD.format("white", i))
    w("</tr> \n")

    w("<tr> \n")
    w(TD.format("white", "text[i+j]"))
    for i in range(n):
        if index_pat < 0:
            if i < start_txt or i >= start_txt + m:
                w(TD.format("white", text[i]))
            else:
                w(TD.format("yellow", text[i]))
        else:
            if i < start_txt + index_pat or i >= start_txt + m:
                w(TD.format("white", text[i]))
            elif i == start_txt + index_pat:
                w(TD.format("green", text[i]))
            else:
                w(TD.format("yellow", text[i]))
    w("</tr> \n")

    w("<tr> \n")
    w(TD.format("white", f"i={start_txt}, j={index_pat}"))
    w("</tr> \n")

    # pattern
    w("<tr> \n")
    w(TD.format("white", "pattern[j]"))
    i = 0
    while i < n:
        if i < start_txt:
            w(EMPTY_TD)
            i += 1
        else:
            for j in range(m):
                if j < index_pat:
                    w(TD.format("white", pattern[j]))
                elif j == index_pat:
                    w(TD.format("green", pattern[j]))
                else:
                    w(TD.format("yellow", pattern[j]))
            i += m
            break
    w("</tr> \n")

    w("<tr> \n")
    w(TD.format("white", "index j"))
    for i in range(n):
        if i < start_txt or i >= start_txt + m:
            w(EMPTY_TD)
        else:
            w(TD.format("white", i - start_txt))
    w("</tr> \n")

    # lastOccurrences
    for i in range(NUM_OF_CHARS):
        if last_occurrences[i] != -1:
            w("<tr> \n")
            w(TD.format("gray", f"lastOccurrences[{i}]"))
            w(TD.format("gray", f" {chr(i)} "))
            w(TD.format("gray", f" {last_occurrences[i]} "))
            w("</tr> \n")
    w("</table> \n")


def array2dot(file_path: str, graph_name: str,
              last_occurrences: list[int], pattern: str, m: int, text: str, n: int,
              index_pat: int, start_txt: int) -> None:
    """Dot Files"""
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{ \n")
        dot_file.write("Array [shape=none, margin=0, label=< \n")
        _print_html_table(dot_file, last_occurrences, pattern, m, text, n,
                          index_pat, start_txt)
        dot_file.write("  >]; \n")
        dot_file.write("} \n")


def array_gen_one_image(graph_name: str, file_name: str, seq_no: int,
                        last_occurrences: list[int], pattern: str, m: int, text: str, n: int,
                        index_pat: int, start_txt: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    array2dot(dot_file_name, graph_name, last_occurrences, pattern, m, text, n,
              index_pat, start_txt)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
