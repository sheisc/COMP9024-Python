"""
Graph.c / Graph.h ported to Python: an adjacency-matrix based undirected graph
and Prim's minimum spanning tree algorithm.
"""
from __future__ import annotations

import os
import sys
from typing import List

# INFINITY_VALUE must align with the type of AdjMatrixElementTy (LONG_MAX in C)
INFINITY_VALUE = 2**63 - 1

# Also see INFINITY_VALUE  (typedef long AdjMatrixElementTy;)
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
        pAdjMatrix ---->  Element(0, 0),   Element(0, 1),    ...,       Element(0, n-1),     // each row has n elements
                          Element(1, 0),   Element(1, 1),    ...,       Element(1, n-1),

                          .....                            Element(u, v)     ...             // (n * u + v) elements away from Element(0, 0)

                          Element(n-1, 0), Element(n-1, 1),  ...,       Element(n-1, n-1)
                          -----------------------------------------------------------
                                      Adjacency Matrix

        pNodes[0], pNodes[1], ..., pNodes[n-1]:  GraphNode objects
    """

    def __init__(self, n: int, is_directed: bool) -> None:
        assert n > 0
        self.p_adj_matrix: List[AdjMatrixElementTy] = [0] * (n * n)
        self.p_nodes: List[GraphNode] = [GraphNode() for _ in range(n)]
        # number of nodes
        self.n: int = n
        # whether it is a directed graph
        self.is_directed: bool = is_directed
        # Added for Dijkstra
        self.distances: List[AdjMatrixElementTy] = [0] * n


# 0 <= u < n,  0 <= v < n
# Element(u, v) is (n * u + v) elements away from Element(0, 0)
def matrix_element(p_graph: Graph, u: int, v: int) -> AdjMatrixElementTy:
    return p_graph.p_adj_matrix[p_graph.n * u + v]


def set_matrix_element(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    p_graph.p_adj_matrix[p_graph.n * u + v] = val


"""
    Create a graph which can contain n nodes
"""
def create_graph(n: int, is_directed: bool) -> Graph:
    return Graph(n, is_directed)


def release_graph(p_graph: Graph) -> None:
    # Memory is reclaimed by Python's garbage collector.
    pass


def is_legal_node_num(p_graph: Graph, u: int) -> bool:
    return 0 <= u < p_graph.n


"""
    Add an undirected edge between u and v
"""
def graph_add_undirected_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    if is_legal_node_num(p_graph, u) and is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)
        set_matrix_element(p_graph, v, u, val)


"""
    Add a directed edge from u to v
"""
def graph_add_directed_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    if is_legal_node_num(p_graph, u) and is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)


"""
    Add a directed edge from u to v, or an undirected edge between u and v
"""
def graph_add_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    if p_graph.is_directed:
        graph_add_directed_edge(p_graph, u, v, val)
    else:
        graph_add_undirected_edge(p_graph, u, v, val)


def graph_add_node(p_graph: Graph, u: int, name: str) -> None:
    if is_legal_node_num(p_graph, u):
        # snprintf(..., MAX_ID_LEN, ...) keeps at most MAX_ID_LEN - 1 characters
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


# Based on graph2dot()
def gen_one_image(p_graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: List[int], parents: List[int]) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, True, visited, parents, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


def generate_distance_str(p_graph: Graph, u: int) -> str:
    if p_graph.distances[u] == INFINITY_VALUE:
        return "INF"
    else:
        return f"{p_graph.distances[u]}"


"""
    Dot Files
"""
def graph2dot(p_graph: Graph, file_path: str, graph_name: str, is_directed_graph: bool,
              display_label: bool, visited: List[int], parents: List[int],
              display_visited: bool) -> None:
    #   FIXME:  check sanity of the parameters.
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
            v_start = u
            if is_directed_graph:
                v_start = 0
            for v in range(v_start, p_graph.n):
                val = matrix_element(p_graph, u, v)
                u_distance = generate_distance_str(p_graph, u)
                v_distance = generate_distance_str(p_graph, v)

                if val:
                    dot_file.write(f"\"Node {p_graph.p_nodes[u].name}:{u_distance}\" {edge_connector_str} "
                                   f"{{\"Node {p_graph.p_nodes[v].name}:{v_distance}\"}}")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    # FIXME:
                    if (parents[v] == u or parents[u] == v) and visited[v] and visited[u]:
                        dot_file.write("[color=red]")
                    dot_file.write("\n")

        #  "0" [color=red]
        for i in range(p_graph.n):
            i_distance = generate_distance_str(p_graph, i)
            if display_visited and visited and visited[i]:
                dot_file.write(f"\"Node {p_graph.p_nodes[i].name}:{i_distance}\" [color=red]\n")
            else:
                dot_file.write(f"\"Node {p_graph.p_nodes[i].name}:{i_distance}\"\n")
        dot_file.write("}\n")


"""
    When this function returns a node id which is less than 0,
    it means the undirected graph is unconnected.
"""
def get_node_id_with_min_distance(distances: List[AdjMatrixElementTy], visited: List[int], n: int) -> int:
    min_val = INFINITY_VALUE
    min_index = -1
    for u in range(n):
        if not visited[u] and distances[u] < min_val:
            min_val = distances[u]
            min_index = u
    #   When min_index is -1,  the undirected graph might be unconnected
    # assert min_index != -1
    return min_index


# static long imgCnt in PrimMST()
img_cnt = 0


"""
    (1) The distances of paths are accumulated in Dijkstra's algorithm
    (2) Only the distances of single edges are tracked in PrimMST's algorithm
"""
def prim_mst(p_graph: Graph, start_node_id: int) -> int:
    global img_cnt
    assert is_legal_node_num(p_graph, start_node_id)

    distances = p_graph.distances
    visited = [0] * p_graph.n
    parents = [-1] * p_graph.n

    #
    for i in range(p_graph.n):
        distances[i] = INFINITY_VALUE

    gen_one_image(p_graph, "PrimMST", "images/PrimMST", img_cnt, visited, parents)

    #
    distances[start_node_id] = 0
    # Find the shortest distances
    for i in range(p_graph.n):
        print(f"============================================== Step {i + 1} "
              f"==============================================\n")
        u = get_node_id_with_min_distance(distances, visited, p_graph.n)
        if u < 0:
            # The undirected graph is unconnected
            return -1

        visited[u] = 1
        print(f"Node {u} is selected\n")
        if parents[u] != -1:
            print(f"\tAdd: {p_graph.p_nodes[parents[u]].name} -- {p_graph.p_nodes[u].name}\n")

        img_cnt += 1
        gen_one_image(p_graph, "PrimMST", "images/PrimMST", img_cnt, visited, parents)

        changed = False
        for v in range(p_graph.n):
            if not visited[v] and matrix_element(p_graph, u, v) != 0 and distances[u] != INFINITY_VALUE:
                if matrix_element(p_graph, u, v) < distances[v]:
                    distances[v] = matrix_element(p_graph, u, v)
                    parents[v] = u
                    changed = True
        if changed:
            img_cnt += 1
            gen_one_image(p_graph, "PrimMST", "images/PrimMST", img_cnt, visited, parents)

    return 0
