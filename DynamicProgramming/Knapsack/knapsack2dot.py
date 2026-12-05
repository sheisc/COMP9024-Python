"""Knapsack2Dot (for visualizing the algorithm).

Python port of src/Knapsack2Dot.c and src/Knapsack2Dot.h.
"""
import os
from typing import TextIO

from knapsack import KnapsackInfo, item_value, item_weight


def is_in_choice_dag(pk: KnapsackInfo, row: int, col: int) -> int:
    return pk.visited[row][col]


def print_html_table(dot_file: TextIO, pk: KnapsackInfo) -> None:
    dot_file.write("<table border=\"0\" cellborder=\"1\" cellspacing=\"0\" cellpadding=\"0\"> \n")

    dot_file.write("<tr> \n")
    dot_file.write("<td width=\"30\" height=\"30\" bgcolor=\"white\">weights</td> \n")
    dot_file.write("<td width=\"30\" height=\"30\" bgcolor=\"white\">values</td> \n")
    dot_file.write("<td width=\"30\" height=\"30\" bgcolor=\"white\">items/capacity</td> \n")

    for j in range(pk.capacity + 1):
        dot_file.write(f"<td width=\"30\" height=\"30\" bgcolor=\"gray\">{j}</td> \n")
    dot_file.write("</tr> \n")

    for i in range(pk.num_of_items + 1):
        dot_file.write("<tr> \n")
        if i != 0:
            dot_file.write(f"<td width=\"30\" height=\"30\" bgcolor=\"white\">{item_weight(pk, i)}</td> \n")
            dot_file.write(f"<td width=\"30\" height=\"30\" bgcolor=\"white\">{item_value(pk, i)}</td> \n")
            dot_file.write(f"<td width=\"30\" height=\"30\" bgcolor=\"gray\">{i}</td> \n")
        else:
            dot_file.write("<td width=\"30\" height=\"30\" bgcolor=\"white\"> </td> \n")
            dot_file.write("<td width=\"30\" height=\"30\" bgcolor=\"white\"> </td> \n")
            dot_file.write("<td width=\"30\" height=\"30\" bgcolor=\"gray\"> 0 </td> \n")
        for j in range(pk.capacity + 1):
            if is_in_choice_dag(pk, i, j):
                dot_file.write(f"<td width=\"30\" height=\"30\" bgcolor=\"green\">{pk.dp_table[i][j]}</td> \n")
            else:
                dot_file.write(f"<td width=\"30\" height=\"30\" bgcolor=\"white\">{pk.dp_table[i][j]}</td> \n")
        dot_file.write("</tr> \n")

    dot_file.write("</table> \n")


def print_choice_dag_in_dot(dot_file: TextIO, pk: KnapsackInfo, row: int, col: int) -> None:
    if pk.visited[row][col]:
        return
    pk.visited[row][col] = 1
    if row == 0:
        # leaf node
        return
    else:
        if col < item_weight(pk, row):
            # Add edge (row, col) --> (row - 1, col)
            if pk.dp_table[row - 1][col] > 0:
                dot_file.write(f"\"({row},{col})\" -> {{\"({row - 1},{col})\"}} \n")
        else:
            k = col - item_weight(pk, row)
            included = item_value(pk, row) + pk.dp_table[row - 1][k]
            excluded = pk.dp_table[row - 1][col]
            # Add edge (row, col) --> (row, k)
            if included >= excluded and included > 0:
                dot_file.write(f"\"({row},{col})\" -> {{\"({row - 1},{k})\"}} [label=\"{item_value(pk, row)}\"]\n")
                print_choice_dag_in_dot(dot_file, pk, row - 1, k)
            # Add edge (row, col) --> (row - 1, col)
            if included <= excluded and excluded > 0:
                dot_file.write(f"\"({row},{col})\" -> {{\"({row - 1},{col})\"}} \n")
                print_choice_dag_in_dot(dot_file, pk, row - 1, col)


def knapsack2dot(file_path: str, graph_name: str, pk: KnapsackInfo, row: int, col: int) -> None:
    """
    Dot Files
    """
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{ \n")

        # dag
        dot_file.write("rankdir=\"LR\"\n")
        for i in range(pk.num_of_items + 1):
            for j in range(pk.capacity + 1):
                pk.visited[i][j] = 0
        print_choice_dag_in_dot(dot_file, pk, row, col)

        # table
        dot_file.write("Array [shape=none, margin=0, label=< \n")
        print_html_table(dot_file, pk)
        dot_file.write("  >]; \n")

        dot_file.write("} \n")


def knapsack_gen_one_image(graph_name: str, file_name: str, seq_no: int, pk: KnapsackInfo, n: int, capacity: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    knapsack2dot(dot_file_name, graph_name, pk, n, capacity)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
