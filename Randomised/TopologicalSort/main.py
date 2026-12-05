"""
Python port of src/main.c
"""
import os
import random
import time

from graph import (CONNECTED, create_graph, release_graph, graph_add_node, graph_add_edge,
                   print_graph, topological_sort)

NUM_OF_NODES = 9


def test_topological_sort(edges: list[list[int]], n: int) -> int:
    # directed graph
    print("########################### TestTopologicalSort() ######################\n\n")

    p_graph = create_graph(NUM_OF_NODES, 1)

    node_names = ["Course 0", "Course 1", "Course 2", "Course 3",
                  "Course 4", "Course 5", "Course 6", "Course 7", "Course 8"]
    # node_names = ["0", "1", "2", "3", "4", "5", "6", "7", "8"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(p_graph, u, node_names[u])

    # Add edges
    for i in range(n):
        graph_add_edge(p_graph, edges[i][0], edges[i][1], edges[i][2])

    print_graph(p_graph)

    topological_sort(p_graph)

    release_graph(p_graph)

    return 0


def main() -> None:
    # like srandom(time(NULL)) in C
    random.seed(int(time.time()))

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    # edges: source node id, target node id, value of the edge
    edges = [
        [0, 2, CONNECTED],
        [0, 3, CONNECTED],
        [0, 4, CONNECTED],
        [1, 3, CONNECTED],
        [1, 4, CONNECTED],
        [2, 5, CONNECTED],
        [2, 6, CONNECTED],
        [3, 2, CONNECTED],
        [3, 6, CONNECTED],
        [3, 7, CONNECTED],
        [4, 7, CONNECTED],
        [4, 8, CONNECTED],
        [5, 8, CONNECTED],
        [6, 8, CONNECTED],
        [7, 8, CONNECTED],
    ]
    test_topological_sort(edges, len(edges))

    # with cycles
    edges2 = [
        [0, 2, CONNECTED],
        [0, 3, CONNECTED],
        [0, 4, CONNECTED],
        [1, 3, CONNECTED],
        [1, 4, CONNECTED],
        [2, 5, CONNECTED],
        [2, 6, CONNECTED],
        [3, 2, CONNECTED],
        [3, 6, CONNECTED],
        [3, 7, CONNECTED],
        [4, 8, CONNECTED],
        [5, 8, CONNECTED],
        [6, 4, CONNECTED],
        [7, 4, CONNECTED],
        [8, 7, CONNECTED],
        [8, 6, CONNECTED],
    ]
    test_topological_sort(edges2, len(edges2))


if __name__ == "__main__":
    main()
