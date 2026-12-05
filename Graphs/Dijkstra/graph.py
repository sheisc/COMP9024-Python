"""
    Graph represented by an adjacency matrix (Python port of src/Graph.c / src/Graph.h).
"""
import os

# INFINITY_VALUE must align with the type of AdjMatrixElementTy (LONG_MAX in C)
INFINITY_VALUE = 2**63 - 1

# Also see INFINITY_VALUE
# AdjMatrixElementTy is a 'long' in C; in Python it is simply an int.
AdjMatrixElementTy = int

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


# Storing information of a graph node
class GraphNode:
    def __init__(self) -> None:
        self.name: str = ""


class Graph:
    """
       Memory Layout (emulated with a flat Python list):
                          -----------------------------------------------------------
        adj_matrix ---->  Element(0, 0),   Element(0, 1),    ...,       Element(0, n-1),     // each row has n elements
                          Element(1, 0),   Element(1, 1),    ...,       Element(1, n-1),

                          .....                            Element(u, v)     ...             // (n * u + v) elements away from Element(0, 0)

                          Element(n-1, 0), Element(n-1, 1),  ...,       Element(n-1, n-1)
                          -----------------------------------------------------------
                                      Adjacency Matrix

       nodes: a list of n GraphNode objects
     """

    def __init__(self, n: int, is_directed: bool) -> None:
        assert n > 0
        self.adj_matrix: list[AdjMatrixElementTy] = [0] * (n * n)
        self.nodes: list[GraphNode] = [GraphNode() for _ in range(n)]
        # number of nodes
        self.n = n
        # whether it is a directed graph
        self.is_directed = is_directed
        """
            Added for Dijkstra

            Memory Layout
                            ---------------------------
                                distances[n-1]


                                distances[1]
            distances ----->    distances[0]
                           ----------------------------
         """
        self.distances: list[AdjMatrixElementTy] = [0] * n


# 0 <= u < n,  0 <= v < n
# Element(u, v) is (n * u + v) elements away from Element(0, 0)
def matrix_element(graph: Graph, u: int, v: int) -> AdjMatrixElementTy:
    return graph.adj_matrix[graph.n * u + v]


def set_matrix_element(graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    graph.adj_matrix[graph.n * u + v] = val


def create_graph(n: int, is_directed: int) -> Graph:
    """
        Create a graph which can contain n nodes
     """
    return Graph(n, bool(is_directed))


def release_graph(graph: Graph) -> None:
    # Python's garbage collector reclaims the memory; kept to mirror ReleaseGraph() in C.
    assert graph
    graph.nodes = []
    graph.adj_matrix = []
    graph.distances = []


def is_legal_node_num(graph: Graph, u: int) -> bool:
    return 0 <= u < graph.n


def graph_add_undirected_edge(graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    """
        Add an undirected edge between u and v
     """
    if is_legal_node_num(graph, u) and is_legal_node_num(graph, v):
        set_matrix_element(graph, u, v, val)
        set_matrix_element(graph, v, u, val)


def graph_add_directed_edge(graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    """
        Add a directed edge from u to v
     """
    if is_legal_node_num(graph, u) and is_legal_node_num(graph, v):
        set_matrix_element(graph, u, v, val)


def graph_add_edge(graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    """
        Add a directed edge from u to v, or an undirected edge between u and v
     """
    if graph.is_directed:
        graph_add_directed_edge(graph, u, v, val)
    else:
        graph_add_undirected_edge(graph, u, v, val)


def graph_add_node(graph: Graph, u: int, name: str) -> None:
    if is_legal_node_num(graph, u):
        # snprintf(..., MAX_ID_LEN, ...) keeps at most MAX_ID_LEN - 1 characters
        graph.nodes[u].name = name[:MAX_ID_LEN - 1]


# for debugging
def print_graph(graph: Graph) -> None:
    print("**********  The Adjacency Matrix ************* ")
    for u in range(graph.n):
        for v in range(graph.n):
            print(f"{matrix_element(graph, u, v)} ", end="")
        print()
    print("\n****** Graph Nodes ********")
    for u in range(graph.n):
        print(f"Graph Node {u}: {graph.nodes[u].name}")
    print()


def gen_one_image(graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: list[int] | None) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(graph, dot_file_name, graph_name, graph.is_directed, True, visited, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def generate_distance_str(graph: Graph, u: int) -> str:
    if graph.distances[u] == INFINITY_VALUE:
        return "INF"
    else:
        return f"{graph.distances[u]}"


"""
    Dot Files
 """


def graph2dot(graph: Graph,
              file_path: str,
              graph_name: str,
              is_directed_graph: bool,
              display_label: bool,
              visited: list[int] | None,
              display_visited: bool) -> None:
    # FIXME:  check sanity of the parameters.
    try:
        dot_file = open(file_path, "w")
    except OSError:
        return
    with dot_file:
        if is_directed_graph:
            edge_connector_str = "->"
            dot_file.write(f"digraph {graph_name} {{\n")
        else:
            edge_connector_str = "--"
            dot_file.write(f"graph {graph_name} {{\n")

        for u in range(graph.n):
            v_start = u
            if is_directed_graph:
                v_start = 0
            for v in range(v_start, graph.n):
                val = matrix_element(graph, u, v)

                u_distance = generate_distance_str(graph, u)
                v_distance = generate_distance_str(graph, v)

                if val:
                    dot_file.write(f"\"Node {graph.nodes[u].name}:{u_distance}\" {edge_connector_str} "
                                   f"{{\"Node {graph.nodes[v].name}:{v_distance}\"}}")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    dot_file.write("\n")
        # "0" [color=red]
        for i in range(graph.n):
            i_distance = generate_distance_str(graph, i)
            if display_visited and visited and visited[i]:
                dot_file.write(f"\"Node {graph.nodes[i].name}:{i_distance}\" [color=red]\n")
            else:
                dot_file.write(f"\"Node {graph.nodes[i].name}:{i_distance}\"\n")
        dot_file.write("}\n")


def get_node_id_with_min_distance(distances: list[AdjMatrixElementTy], visited: list[int], n: int) -> int:
    min_val = INFINITY_VALUE
    min_index = -1
    for u in range(n):
        if not visited[u] and distances[u] <= min_val:
            min_val = distances[u]
            min_index = u
    assert min_index != -1
    return min_index


def print_table_line(graph: Graph) -> None:
    print("\t-----------", end="")
    for i in range(graph.n):
        print("---------", end="")
    print()


def print_distances_and_visited(graph: Graph, distances: list[AdjMatrixElementTy], visited: list[int],
                                pre_node_ids: list[int] | None) -> None:
    print_table_line(graph)

    print("\tnode id:   ", end="")
    for i in range(graph.n):
        print(f"{i:9d}", end="")
    print()

    print_table_line(graph)

    print("\tdistances: ", end="")
    for i in range(graph.n):
        if distances[i] == INFINITY_VALUE:
            print(f"{'INF':>9}", end="")
        else:
            print(f"{distances[i]:9d}", end="")
    print()

    print("\tvisited:   ", end="")
    for i in range(graph.n):
        print(f"{visited[i]:9d}", end="")
    print()

    if pre_node_ids:
        print("\tpreNodeIds:", end="")
        for i in range(graph.n):
            print(f"{pre_node_ids[i]:9d}", end="")

    print()

    print_table_line(graph)

    print()


img_cnt = 0


def dijkstra(graph: Graph, start_node_id: int) -> None:
    global img_cnt
    assert is_legal_node_num(graph, start_node_id)

    distances = graph.distances
    visited = [0] * graph.n

    img_cnt = 0

    #
    for i in range(graph.n):
        distances[i] = INFINITY_VALUE
        visited[i] = 0

    if graph.is_directed:
        gen_one_image(graph, "DijkstraDirected", "images/DijkstraDirected", img_cnt, visited)
    else:
        gen_one_image(graph, "DijkstraUndirected", "images/DijkstraUndirected", img_cnt, visited)
    #
    distances[start_node_id] = 0
    # Find the shortest distances
    for i in range(graph.n):
        print(f"============================================== Step {i + 1} "
              f"==============================================\n")
        u = get_node_id_with_min_distance(distances, visited, graph.n)
        print_distances_and_visited(graph, distances, visited, None)

        visited[u] = 1
        print(f"Node {u} is selected\n")

        img_cnt += 1

        if graph.is_directed:
            gen_one_image(graph, "DijkstraDirected", "images/DijkstraDirected", img_cnt, visited)
        else:
            gen_one_image(graph, "DijkstraUndirected", "images/DijkstraUndirected", img_cnt, visited)
        changed = False
        for v in range(graph.n):
            if not visited[v] and matrix_element(graph, u, v) != 0 and distances[u] != INFINITY_VALUE:
                if distances[u] + matrix_element(graph, u, v) < distances[v]:
                    print(f"Updating distances[{v}]: {start_node_id} --> ... --> {u} --> {v}; "
                          f"distance from {u} to {v} is {matrix_element(graph, u, v)}\n")
                    distances[v] = distances[u] + matrix_element(graph, u, v)
                    changed = True
        if changed:
            img_cnt += 1

            if graph.is_directed:
                gen_one_image(graph, "DijkstraDirected", "images/DijkstraDirected", img_cnt, visited)
            else:
                gen_one_image(graph, "DijkstraUndirected", "images/DijkstraUndirected", img_cnt, visited)
        print_distances_and_visited(graph, distances, visited, None)
    # Output the shortest distances
    for v in range(graph.n):
        if distances[v] == INFINITY_VALUE:
            print(f"Shortest path from node {graph.nodes[start_node_id].name} "
                  f"to node {graph.nodes[v].name}: INF ")
        else:
            print(f"Shortest path from node {graph.nodes[start_node_id].name} "
                  f"to node {graph.nodes[v].name}: {distances[v]}")
