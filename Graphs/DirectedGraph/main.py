import os

from graph import (CONNECTED, create_graph, graph_add_node, graph_add_edge,
                   print_graph, gen_one_image, release_graph)


NUM_OF_NODES = 8


def main() -> int:
    # Create a directed graph with 8 nodes
    graph = create_graph(NUM_OF_NODES, 1)

    # node_names = ["A", "B", "C", "D", "E", "F", "G", "H"]
    node_names = ["0", "1", "2", "3", "4", "5", "6", "7"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(graph, u, node_names[u])
    # edges: source node id, target/destination node id, value of the edge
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
        graph_add_edge(graph, e[0], e[1], e[2])

    print_graph(graph)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    gen_one_image(graph, "OurDirectedGraph", "images/OurDirectedGraph", 0, None)

    release_graph(graph)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
