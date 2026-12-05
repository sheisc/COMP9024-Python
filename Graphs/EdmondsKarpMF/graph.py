"""
Graph.c / Graph.h ported to Python: an adjacency-matrix based graph
and the Edmonds-Karp maximum-flow algorithm.
"""
from __future__ import annotations

import os
import sys
from typing import List, Optional

from queue_adt import (create_queue, queue_dequeue, queue_enqueue,
                       queue_is_empty, release_queue)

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

        pOrigMatrix has the same layout and keeps the original capacities.

        pNodes[0], pNodes[1], ..., pNodes[n-1]:  GraphNode objects
    """

    def __init__(self, n: int, is_directed: bool) -> None:
        assert n > 0
        self.p_adj_matrix: List[AdjMatrixElementTy] = [0] * (n * n)
        self.p_orig_matrix: List[AdjMatrixElementTy] = [0] * (n * n)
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


def orig_element(p_graph: Graph, u: int, v: int) -> AdjMatrixElementTy:
    return p_graph.p_orig_matrix[p_graph.n * u + v]


def set_orig_element(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    p_graph.p_orig_matrix[p_graph.n * u + v] = val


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

        set_orig_element(p_graph, u, v, val)
        set_orig_element(p_graph, v, u, val)


"""
    Add a directed edge from u to v
"""
def graph_add_directed_edge(p_graph: Graph, u: int, v: int, val: AdjMatrixElementTy) -> None:
    if is_legal_node_num(p_graph, u) and is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)

        set_orig_element(p_graph, u, v, val)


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


def print_path(p_graph: Graph, source: int, sink: int,
               parents: List[int], path_flow: AdjMatrixElementTy) -> None:
    # Print the path from source to sink
    print("Path: ", end="")
    path: List[int] = []
    v = sink
    while v != source:
        path.append(v)
        v = parents[v]
    path.append(source)

    for i in range(len(path) - 1, -1, -1):
        print(p_graph.p_nodes[path[i]].name, end="")
        if i > 0:
            print(" -> ", end="")
    print(f", Flow: {path_flow}")


def get_path_in_bfs(p_graph: Graph, source: int, sink: int,
                    parents: List[int], visited: List[int]) -> bool:
    for i in range(p_graph.n):
        visited[i] = 0

    p_queue = create_queue()

    queue_enqueue(p_queue, source)
    visited[source] = 1
    parents[source] = -1

    while not queue_is_empty(p_queue):
        u = queue_dequeue(p_queue)
        for v in range(p_graph.n):
            if not visited[v] and matrix_element(p_graph, u, v) > 0:
                queue_enqueue(p_queue, v)
                visited[v] = 1
                parents[v] = u
                if v == sink:
                    release_queue(p_queue)
                    return True
    print()
    release_queue(p_queue)
    return False


img_count = 0


def edmonds_karp_mf(p_graph: Graph, source: int, sink: int) -> AdjMatrixElementTy:
    global img_count

    parents = [-1] * p_graph.n
    visited = [0] * p_graph.n
    path = [-1] * p_graph.n

    max_flow: AdjMatrixElementTy = 0

    length = 0

    gen_one_image(p_graph, "EdmondsKarpMF", "images/EdmondsKarpMF", img_count, visited, path, 0, False)
    img_count += 1

    while get_path_in_bfs(p_graph, source, sink, parents, visited):
        path_flow: AdjMatrixElementTy = INFINITY_VALUE

        length = 0
        path[length] = sink
        length += 1

        # Get the minimum capacity in the found path
        v = sink
        while v != source:
            u = parents[v]

            path[length] = u
            length += 1

            if matrix_element(p_graph, u, v) < path_flow:
                path_flow = matrix_element(p_graph, u, v)
            v = parents[v]

        gen_one_image(p_graph, "EdmondsKarpMF", "images/EdmondsKarpMF", img_count, visited, path, length, True)
        img_count += 1

        v = sink
        while v != source:
            u = parents[v]
            set_matrix_element(p_graph, u, v, matrix_element(p_graph, u, v) - path_flow)
            set_matrix_element(p_graph, v, u, matrix_element(p_graph, v, u) + path_flow)
            v = parents[v]

        max_flow += path_flow
        #
        print_path(p_graph, source, sink, parents, path_flow)

        gen_one_image(p_graph, "EdmondsKarpMF", "images/EdmondsKarpMF", img_count, visited, path, 0, True)
        img_count += 1

        gen_one_image(p_graph, "EdmondsKarpMF", "images/EdmondsKarpMF", img_count, visited, path, 0, False)
        img_count += 1

    return max_flow


###################### Graph2Dot ################################################

def gen_one_image(p_graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: Optional[List[int]], path: Optional[List[int]], length: int,
                  display_reversed_edges: bool) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, True,
              visited, True, path, length, display_reversed_edges)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


def is_in_path(u: int, path: Optional[List[int]], length: int) -> bool:
    if path is None:
        return False
    for i in range(length):
        if path[i] == u:
            return True
    return False


"""
    Dot Files
"""
def graph2dot(p_graph: Graph, file_path: str, graph_name: str, is_directed_graph: bool,
              display_label: bool, visited: Optional[List[int]], display_visited: bool,
              path: Optional[List[int]], length: int, display_reversed_edges: bool) -> None:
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
                orig_val = orig_element(p_graph, u, v)

                if val or orig_val:
                    if orig_val == 0 and not display_reversed_edges:
                        continue
                    dot_file.write(f"\"{p_graph.p_nodes[u].name}\" {edge_connector_str} "
                                   f"{{\"{p_graph.p_nodes[v].name}\"}}")
                    if orig_val == 0:
                        dot_file.write(f" [label=\"0/{val}\"]")
                        dot_file.write(" [color=red] ")
                    else:
                        dot_file.write(f" [label=\"{orig_val - val}/{orig_val}\"]")
                        if val == 0:
                            dot_file.write(" [color=gray] ")
                    dot_file.write("\n")

        #  "0" [color=red]
        for i in range(p_graph.n):
            # if display_visited and visited and visited[i]:
            #     dot_file.write(f"\"{p_graph.p_nodes[i].name}\" [color=red]")
            # else:
            #     dot_file.write(f"\"{p_graph.p_nodes[i].name}\"")
            dot_file.write(f"\"{p_graph.p_nodes[i].name}\"")
            if is_in_path(i, path, length):
                dot_file.write(" [shape=box]\n")
            else:
                dot_file.write("\n")
        dot_file.write("}\n")
