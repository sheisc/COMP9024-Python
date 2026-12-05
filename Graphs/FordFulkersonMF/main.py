import os
import sys

from graph import (create_graph, ford_fulkerson_mf, graph_add_edge, graph_add_node,
                   print_graph, release_graph)

NUM_OF_NODES = 6


def test_ford_fulkerson_mf() -> int:
    # Create a directed graph with 6 nodes
    p_graph = create_graph(NUM_OF_NODES, True)

    node_names = ["Source", "Node1", "Node2", "Node3", "Node4", "Sink"]
    # node_names = ["0", "1", "2", "3", "4", "5"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(p_graph, u, node_names[u])

    # edges: source node id, target node id, value of the edge
    edges = [
        (0, 1, 3),
        (0, 2, 7),
        (1, 3, 3),
        (1, 4, 4),
        (2, 1, 5),

        (2, 4, 3),
        (3, 4, 3),
        (3, 5, 2),
        (4, 5, 6),
    ]

    # Add edges
    for e in edges:
        graph_add_edge(p_graph, e[0], e[1], e[2])

    print_graph(p_graph)

    sys.stdout.flush()
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    max_flow = ford_fulkerson_mf(p_graph, 0, 5)

    print(f"Max flow is {max_flow} \n")

    release_graph(p_graph)

    return 0


def main() -> int:
    print("\n########################### TestFordFulkersonMF() ######################\n")
    test_ford_fulkerson_mf()
    return 0


if __name__ == "__main__":
    sys.exit(main())
