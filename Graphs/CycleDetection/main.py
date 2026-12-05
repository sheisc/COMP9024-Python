import os

from stack import test_iterator
from graph import (CONNECTED, create_graph, graph_add_node, graph_add_edge,
                   print_graph, has_cycle, release_graph)


NUM_OF_NODES = 8


def test_cycle_detection(is_directed: int) -> int:
    # Create a directed graph with 8 nodes
    graph = create_graph(NUM_OF_NODES, is_directed)

    # node_names = ["A", "B", "C", "D", "E", "F", "G", "H"]
    node_names = ["0", "1", "2", "3", "4", "5", "6", "7"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(graph, u, node_names[u])
    # edges: source node id, target node id, value of the edge
    edges = [
        [0, 2, CONNECTED],
        [1, 5, CONNECTED],
        [2, 1, CONNECTED],
        [2, 4, CONNECTED],
        [2, 5, CONNECTED],
        [3, 0, CONNECTED],
        [4, 0, CONNECTED],
        [4, 7, CONNECTED],
        [6, 2, CONNECTED],
        [7, 6, CONNECTED],
    ]

    # Add edges
    for e in edges:
        graph_add_edge(graph, e[0], e[1], e[2])

    print_graph(graph)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    # os.system("rm -f images/*.dot images/*.png")

    if has_cycle(graph):
        print("The graph is cyclic.")
    else:
        print("The graph is acyclic.")

    release_graph(graph)

    # test_iterator()

    return 0


def main() -> int:
    test_iterator()
    # directed graph
    print("########################### TestCycleDetection(directed) ######################\n\n")
    test_cycle_detection(1)
    print("\n\n\n\n\n########################### TestCycleDetection(undirected) ######################\n\n")
    # undirected graph
    test_cycle_detection(0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
