"""
Graph.c / Graph.h ported to Python: an adjacency-matrix based undirected graph
and Kruskal's minimum spanning tree algorithm.
"""
from __future__ import annotations

import functools
import os
import sys
from typing import List, Optional

from disjoint_sets import (create_disjoint_sets, disjoint_sets_find,
                           disjoint_sets_union, release_disjoint_sets)

# INFINITY_VALUE must align with the type of AdjMatrixElementTy (LONG_MAX in C)
INFINITY_VALUE = 2**63 - 1

# Also see INFINITY_VALUE  (typedef long AdjMatrixElementTy;)
AdjMatrixElementTy = int

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


# Structure to represent an edge
class GraphEdge:
    def __init__(self, u: int = 0, v: int = 0, weight: AdjMatrixElementTy = 0) -> None:
        self.u = u
        self.v = v
        self.weight = weight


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


def gen_one_image(p_graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: Optional[List[int]], p_mst_edges: List[GraphEdge],
                  edges_added: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed,
              True, visited, p_mst_edges, edges_added, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


# FIXME:
def is_edge_in_mst(u: int, v: int, p_mst_edges: List[GraphEdge], edges_added: int) -> bool:
    for i in range(edges_added):
        # undirected edge:  u --> v,  v --> u
        if (u == p_mst_edges[i].u and v == p_mst_edges[i].v) or \
           (v == p_mst_edges[i].u and u == p_mst_edges[i].v):
            return True
    return False


"""
    Dot Files
"""
def graph2dot(p_graph: Graph, file_path: str, graph_name: str, is_directed_graph: bool,
              display_label: bool, visited: Optional[List[int]],
              p_mst_edges: List[GraphEdge], edges_added: int, display_visited: bool) -> None:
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
                if val:
                    dot_file.write(f"\"Node {p_graph.p_nodes[u].name}\" {edge_connector_str} "
                                   f"{{\"Node {p_graph.p_nodes[v].name}\"}}")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    # FIXME:
                    if is_edge_in_mst(u, v, p_mst_edges, edges_added):
                        dot_file.write("[color=red]")
                    dot_file.write("\n")

        #  "0" [color=red]
        for i in range(p_graph.n):
            if display_visited and visited and visited[i]:
                dot_file.write(f"\"Node {p_graph.p_nodes[i].name}\" [color=red]\n")
            else:
                dot_file.write(f"\"Node {p_graph.p_nodes[i].name}\"\n")
        dot_file.write("}\n")


def compare_two_edges(edge_a: GraphEdge, edge_b: GraphEdge) -> int:
    return edge_a.weight - edge_b.weight


img_count = 0


def kruskal_mst(p_graph: Graph) -> None:
    global img_count
    assert not p_graph.is_directed

    # collect all the edges (u <= v, each undirected edge once)
    p_all_edges: List[GraphEdge] = []
    for u in range(p_graph.n):
        for v in range(u, p_graph.n):
            # FIXME:
            if matrix_element(p_graph, u, v) != 0:
                p_all_edges.append(GraphEdge(u, v, matrix_element(p_graph, u, v)))
    edge_count = len(p_all_edges)
    if edge_count == 0:
        return

    # at most n edges (the C code allocated n slots)
    p_mst_edges: List[GraphEdge] = [GraphEdge() for _ in range(p_graph.n)]

    djs = create_disjoint_sets(p_graph.n)

    edges_added = 0

    # qsort() in C; Python's sort is stable
    p_all_edges.sort(key=functools.cmp_to_key(compare_two_edges))
    gen_one_image(p_graph, "KruskalMST", "images/KruskalMST",
                  img_count, None, p_mst_edges, edges_added)
    img_count += 1
    for i in range(edge_count):
        u_rep = disjoint_sets_find(djs, p_all_edges[i].u)
        v_rep = disjoint_sets_find(djs, p_all_edges[i].v)

        print(f"============================================== Step {i + 1} "
              f"==============================================\n")
        print(f"\tAdd: {p_graph.p_nodes[p_all_edges[i].u].name} -- "
              f"{p_graph.p_nodes[p_all_edges[i].v].name}\n")

        p_mst_edges[edges_added] = p_all_edges[i]

        #
        gen_one_image(p_graph, "KruskalMST", "images/KruskalMST",
                      img_count, None, p_mst_edges, edges_added + 1)
        img_count += 1
        if u_rep != v_rep:
            disjoint_sets_union(djs, u_rep, v_rep)
            edges_added += 1
        else:
            print("Cycle detected.")

    release_disjoint_sets(djs)
