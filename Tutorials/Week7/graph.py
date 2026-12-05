"""A graph based on an adjacency matrix (Python port of src/Graph.c / Graph.h)."""
from __future__ import annotations

import os

from stack import (STACK_ITEM_T, create_stack, release_stack, stack_is_empty,
                   stack_pop, stack_push)

# INFINITY_VALUE must align with the type of AdjMatrixElementTy (C: LONG_MAX)
INFINITY_VALUE = 2**63 - 1

# Also see INFINITY_VALUE
# typedef long AdjMatrixElementTy;
AdjMatrixElementTy = int

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


# Storing information of a graph node
class GraphNode:
    def __init__(self) -> None:
        self.name: str = ""


class Graph:
    def __init__(self, n: int, is_directed: bool) -> None:
        # Memory Layout (emulated by a flat Python list of n * n elements):
        #                   -----------------------------------------------------------
        # p_adj_matrix ---> Element(0, 0),   Element(0, 1),    ...,       Element(0, n-1),     // each row has n elements
        #                   Element(1, 0),   Element(1, 1),    ...,       Element(1, n-1),
        #                   .....                            Element(u, v)     ...             // (n * u + v) elements away from Element(0, 0)
        #                   Element(n-1, 0), Element(n-1, 1),  ...,       Element(n-1, n-1)
        #                   -----------------------------------------------------------
        self.p_adj_matrix: list[AdjMatrixElementTy] = [0] * (n * n)
        # p_nodes[0], p_nodes[1], ..., p_nodes[n-1]
        self.p_nodes: list[GraphNode] = [GraphNode() for _ in range(n)]
        # number of nodes
        self.n: int = n
        # whether it is a directed graph
        self.is_directed: bool = is_directed
        # Added for Dijkstra
        self.distances: list[AdjMatrixElementTy] = [0] * n


# 0 <= u < n,  0 <= v < n
# Element(u, v) is (n * u + v) elements away from Element(0, 0)
def matrix_element(p_graph: Graph, u: int, v: int) -> AdjMatrixElementTy:
    return p_graph.p_adj_matrix[p_graph.n * u + v]


def set_matrix_element(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    p_graph.p_adj_matrix[p_graph.n * u + v] = val


def create_graph(n: int, is_directed: bool) -> Graph:
    """Create a graph which can contain n nodes"""
    assert n > 0
    return Graph(n, is_directed)


def release_graph(p_graph: Graph) -> None:
    assert p_graph
    p_graph.p_nodes = []
    p_graph.p_adj_matrix = []
    p_graph.distances = []


def _is_legal_node_num(p_graph: Graph, u: int) -> bool:
    return 0 <= u < p_graph.n


def graph_add_undirected_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    """Add an undirected edge between u and v"""
    if _is_legal_node_num(p_graph, u) and _is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)
        set_matrix_element(p_graph, v, u, val)


def graph_add_directed_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    """Add a directed edge from u to v"""
    if _is_legal_node_num(p_graph, u) and _is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)


def graph_add_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    """Add a directed edge from u to v, or an undirected edge between u and v"""
    if p_graph.is_directed:
        graph_add_directed_edge(p_graph, u, v, val)
    else:
        graph_add_undirected_edge(p_graph, u, v, val)


def graph_add_node(p_graph: Graph, u: int, name: str) -> None:
    if _is_legal_node_num(p_graph, u):
        p_graph.p_nodes[u].name = name[:MAX_ID_LEN - 1]


# for debugging
def print_graph(p_graph: Graph) -> None:
    print("**********  The Adjacency Matrix ************* ")
    for u in range(p_graph.n):
        for v in range(p_graph.n):
            print(f"{matrix_element(p_graph, u, v)} ", end="")
        print()
    print("\n****** Graph Nodes ********")
    for u in range(p_graph.n):
        print(f"Graph Node {u}: {p_graph.p_nodes[u].name}")
    print()


def gen_one_image(p_graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: list[int] | None) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, True, visited, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


def _generate_distance_str(p_graph: Graph, u: int) -> str:
    if p_graph.distances[u] == INFINITY_VALUE:
        return "INF"
    return f"{p_graph.distances[u]}"


"""
    Dot Files

1.  Directed graph with labels

    digraph ShortestGraph {
    "3" -> {"0"} [label="4"]
    "3" -> {"4"} [label="2"]
    ...
    }

2. Undirected graph without labels

    graph DfsGraph {
    "3" -- {"0"}
    "0" -- {"2"}
    ...
    }

3.  Once we get a dot file, we can convert it into a png file.

$ dot -T png images/RecursiveDFS_0000.dot -o images/RecursiveDFS_0000.png
"""


def graph2dot(p_graph: Graph, file_path: str, graph_name: str, is_directed_graph: bool,
              display_label: bool, visited: list[int] | None, display_visited: bool) -> None:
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

        for u in range(p_graph.n):
            v_start = 0 if is_directed_graph else u
            for v in range(v_start, p_graph.n):
                val = matrix_element(p_graph, u, v)
                if val:
                    u_distance = _generate_distance_str(p_graph, u)
                    v_distance = _generate_distance_str(p_graph, v)
                    dot_file.write(f'"Node {p_graph.p_nodes[u].name}:{u_distance}" {edge_connector_str} '
                                   f'{{"Node {p_graph.p_nodes[v].name}:{v_distance}"}}')
                    if display_label:
                        dot_file.write(f' [label="{val}"]')
                    dot_file.write("\n")

        # "Node 0:0" [color=red]
        for i in range(p_graph.n):
            i_distance = _generate_distance_str(p_graph, i)
            if display_visited and visited and visited[i]:
                dot_file.write(f'"Node {p_graph.p_nodes[i].name}:{i_distance}" [color=red]\n')
            else:
                dot_file.write(f'"Node {p_graph.p_nodes[i].name}:{i_distance}"\n')
        dot_file.write("}\n")


def _get_node_id_with_min_distance(distances: list[AdjMatrixElementTy], visited: list[int], n: int) -> int:
    min_val = INFINITY_VALUE
    min_index = -1
    for u in range(n):
        if not visited[u] and distances[u] <= min_val:
            min_val = distances[u]
            min_index = u
    assert min_index != -1
    return min_index


def _print_table_line(p_graph: Graph) -> None:
    print("\t-----------", end="")
    for _ in range(p_graph.n):
        print("---------", end="")
    print()


def _print_distances_and_visited(p_graph: Graph, distances: list[AdjMatrixElementTy], visited: list[int],
                                 pre_node_ids: list[int] | None) -> None:
    _print_table_line(p_graph)

    print("\tnode id:   ", end="")
    for i in range(p_graph.n):
        print(f"{i:9d}", end="")
    print()

    _print_table_line(p_graph)

    print("\tdistances: ", end="")
    for i in range(p_graph.n):
        if distances[i] == INFINITY_VALUE:
            print(f"{'INF':>9s}", end="")
        else:
            print(f"{distances[i]:9d}", end="")
    print()

    print("\tvisited:   ", end="")
    for i in range(p_graph.n):
        print(f"{visited[i]:9d}", end="")
    print()

    if pre_node_ids:
        print("\tpreNodeIds:", end="")
        for i in range(p_graph.n):
            print(f"{pre_node_ids[i]:9d}", end="")

    print()

    _print_table_line(p_graph)

    print()


# C: "static long cnt" inside Dijkstra()
_dijkstra_cnt = 0


def dijkstra(p_graph: Graph, start_node_id: int) -> None:
    global _dijkstra_cnt
    assert _is_legal_node_num(p_graph, start_node_id)

    distances = p_graph.distances
    visited = [0] * p_graph.n

    for i in range(p_graph.n):
        distances[i] = INFINITY_VALUE
        visited[i] = 0

    gen_one_image(p_graph, "Dijkstra", "images/Dijkstra", _dijkstra_cnt, visited)
    distances[start_node_id] = 0
    # Find the shortest distances
    for i in range(p_graph.n):
        print(f"============================================== Step {i + 1} "
              f"==============================================\n")
        u = _get_node_id_with_min_distance(distances, visited, p_graph.n)
        _print_distances_and_visited(p_graph, distances, visited, None)

        visited[u] = 1
        print(f"Node {u} is selected\n")

        _dijkstra_cnt += 1
        gen_one_image(p_graph, "Dijkstra", "images/Dijkstra", _dijkstra_cnt, visited)

        changed = False
        for v in range(p_graph.n):
            if not visited[v] and matrix_element(p_graph, u, v) != 0 and distances[u] != INFINITY_VALUE:
                if distances[u] + matrix_element(p_graph, u, v) < distances[v]:
                    print(f"Updating distances[{v}]: {start_node_id} --> ... --> {u} --> {v}; "
                          f"distance from {u} to {v} is {matrix_element(p_graph, u, v)}\n")
                    distances[v] = distances[u] + matrix_element(p_graph, u, v)
                    changed = True
        if changed:
            _dijkstra_cnt += 1
            gen_one_image(p_graph, "Dijkstra", "images/Dijkstra", _dijkstra_cnt, visited)
        _print_distances_and_visited(p_graph, distances, visited, None)
    # Output the shortest distances
    for v in range(p_graph.n):
        if distances[v] == INFINITY_VALUE:
            print(f"Shortest path from node {p_graph.p_nodes[start_node_id].name} "
                  f"to node {p_graph.p_nodes[v].name}: INF ")
        else:
            print(f"Shortest path from node {p_graph.p_nodes[start_node_id].name} "
                  f"to node {p_graph.p_nodes[v].name}: {distances[v]}")


# The C version disables the following code with "#if 0".
# Here it is kept as an unused string literal; complete Q1-Q5 and turn it into code.
"""
    Please complete the code in Q1-Q5.

    Q1:  test whether u and v are the same node or not
    Q2:  get v's predecessor and save the predecessor's node id in v
    Q3:  get the name of node nid
    Q4:  set node start_node_id to be the predecessor of itself
    Q5:  set node u to be the predecessor of node v


# Display the path from u to v.
def _display_path(p_graph: Graph, pre_node_ids: list[int], u: int, v: int) -> None:
    p_stack = create_stack()
    stack_push(p_stack, v)
    while ______Q1______:
        ______Q2______
        stack_push(p_stack, v)
    print("\t", end="")
    while not stack_is_empty(p_stack):
        nid = stack_pop(p_stack)
        print(f"{______Q3______}", end="")
        if not stack_is_empty(p_stack):
            print(" --> ", end="")
    print()
    release_stack(p_stack)


NO_PRE_NODE = -1

_dijkstra2_cnt = 0


def dijkstra2(p_graph: Graph, start_node_id: int) -> None:
    global _dijkstra2_cnt
    assert _is_legal_node_num(p_graph, start_node_id)

    distances = p_graph.distances
    visited = [0] * p_graph.n
    pre_node_ids = [NO_PRE_NODE] * p_graph.n

    for i in range(p_graph.n):
        distances[i] = INFINITY_VALUE
    gen_one_image(p_graph, "Dijkstra2", "images/Dijkstra2", _dijkstra2_cnt, visited)
    distances[start_node_id] = 0
    ______Q4______

    for i in range(p_graph.n):
        u = _get_node_id_with_min_distance(distances, visited, p_graph.n)
        visited[u] = 1

        _dijkstra2_cnt += 1
        gen_one_image(p_graph, "Dijkstra2", "images/Dijkstra2", _dijkstra2_cnt, visited)

        for v in range(p_graph.n):
            if not visited[v] and matrix_element(p_graph, u, v) != 0 and distances[u] != INFINITY_VALUE:
                if distances[u] + matrix_element(p_graph, u, v) < distances[v]:
                    distances[v] = distances[u] + matrix_element(p_graph, u, v)
                    ______Q5______

    for v in range(p_graph.n):
        if distances[v] == INFINITY_VALUE:
            print(f"Shortest path from node {p_graph.p_nodes[start_node_id].name} "
                  f"to node {p_graph.p_nodes[v].name}: INF ")
        else:
            print(f"Shortest path from node {p_graph.p_nodes[start_node_id].name} "
                  f"to node {p_graph.p_nodes[v].name}: {distances[v]}")
            _display_path(p_graph, pre_node_ids, start_node_id, v)
"""
