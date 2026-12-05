import inspect
import os

import graph  # for the exercise call below (uncomment it after completing Q1-Q5)
from graph import (CONNECTED, create_graph, graph_add_edge, graph_add_node,
                   print_graph, recursive_dfs, release_graph)

NUM_OF_NODES = 8


def main() -> int:
    # Create a directed graph with 8 nodes
    p_graph = create_graph(NUM_OF_NODES, True)

    # node_names = ["A", "B", "C", "D", "E", "F", "G", "H"]
    node_names = ["0", "1", "2", "3", "4", "5", "6", "7"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(p_graph, u, node_names[u])
    # edges: source node id, target node id, value of the edge
    edges = [
        [3, 0, CONNECTED],
        [0, 2, CONNECTED],
        [0, 4, CONNECTED],
        [4, 2, CONNECTED],

        [2, 5, CONNECTED],
        [2, 1, CONNECTED],
        [2, 6, CONNECTED],
        [1, 5, CONNECTED],
        [6, 7, CONNECTED],
    ]

    # Add edges
    for e in edges:
        graph_add_edge(p_graph, e[0], e[1], e[2])

    print_graph(p_graph)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    u = 3

    print(f"RecursiveDFS() starting from node {u}:\n")
    recursive_dfs(p_graph, u)

    print(f"\n\nNonRecursiveDFS() starting from node {u}:")
    line = inspect.currentframe().f_lineno + 2
    print(f"After completing the code in Q1-Q5 (graph.py), please also uncomment line {line} in main.py:\n")
    # graph.non_recursive_dfs(p_graph, u)

    release_graph(p_graph)
    return 0


if __name__ == "__main__":
    main()
