import os

from graph import (create_graph, graph_add_node, graph_add_edge,
                   print_graph, dijkstra, release_graph)


NUM_OF_NODES = 8


def test_dijkstra(is_directed: int) -> int:
    # Create a directed graph with 8 nodes
    graph = create_graph(NUM_OF_NODES, is_directed)

    # node_names = ["A", "B", "C", "D", "E", "F", "G", "H"]
    node_names = ["0", "1", "2", "3", "4", "5", "6", "7"]

    # Add nodes
    for u in range(NUM_OF_NODES):
        graph_add_node(graph, u, node_names[u])
    # edges: source node id, target node id, value of the edge
    edges = [
        [3, 0, 4],
        [3, 4, 2],
        [0, 2, 3],
        [0, 4, 4],
        [4, 2, 4],

        [4, 6, 5],
        [2, 5, 5],
        [1, 2, 2],
        [1, 5, 2],
        [6, 5, 5],
        [6, 7, 3],
    ]

    # Add edges
    for e in edges:
        graph_add_edge(graph, e[0], e[1], e[2])

    print_graph(graph)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    # os.system("rm -f images/*.dot images/*.png")

    u = 3

    print(f"Dijkstra() starting from node {u}:\n")
    dijkstra(graph, u)

    release_graph(graph)

    return 0


def main() -> int:
    # directed graph
    print("########################### TestDijkstra(directed) ######################\n\n")
    test_dijkstra(1)
    print("\n\n\n\n\n########################### TestDijkstra(undirected) ######################\n\n")
    # undirected graph
    test_dijkstra(0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
