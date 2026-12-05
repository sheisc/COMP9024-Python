import os
import sys

from graph import (create_graph, graph_add_edge, graph_add_node, print_graph,
                   release_graph, tsp_nearest_neighbour, tsp_permute)

NUM_OF_NODES = 6


def test_traveling_salesman(is_directed: bool) -> int:
    # Create a graph with 6 nodes
    p_graph = create_graph(NUM_OF_NODES, is_directed)
    node_names = ["City0", "City1", "City2", "City3", "City4", "City5"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(p_graph, u, node_names[u])
    # edges: source node id, target node id, value of the edge
    edges = [
        (0, 1, 2),
        (0, 2, 2),
        (0, 3, 5),
        (0, 4, 9),
        (0, 5, 3),

        (1, 2, 4),
        (1, 3, 6),
        (1, 4, 7),
        (1, 5, 8),
        (2, 3, 8),

        (2, 4, 6),
        (2, 5, 3),
        (3, 4, 4),
        (3, 5, 9),
        (4, 5, 10),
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

    tsp_permute(p_graph)

    tsp_nearest_neighbour(p_graph, 0)

    # tsp_nearest_neighbour(p_graph, 1)

    release_graph(p_graph)

    return 0


def main() -> int:
    print("\n\n\n\n\n########################### TestTravelingSalesman(undirected) ######################\n\n")
    # undirected graph
    test_traveling_salesman(False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
