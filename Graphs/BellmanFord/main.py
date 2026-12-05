import os

from graph import (create_graph, graph_add_node, graph_add_edge,
                   print_graph, bellman_ford, release_graph)


NUM_OF_NODES = 6


def main() -> int:
    # Create a directed graph with 5 nodes
    graph = create_graph(NUM_OF_NODES, 1)

    # node_names = ["A", "B", "C", "D", "E"]
    node_names = ["0", "1", "2", "3", "4", "5"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(graph, u, node_names[u])
    # edges: source node id, target node id, value of the edge
    edges = [
        [5, 4, 15],
        [4, 3, 20],
        [3, 2, 15],
        [2, 1, 10],
        [1, 0, -100],
        [5, 0, 10],

        # Forming a negative cycle
        [0, 5, 20]
    ]
    # Add edges
    for e in edges:
        graph_add_edge(graph, e[0], e[1], e[2])

    print_graph(graph)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    u = 5

    print(f"BellmanFord() starting from node {u}:\n")
    neg_cycles = bellman_ford(graph, u)
    if neg_cycles:
        print("Negative cycles detected.")

    release_graph(graph)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
