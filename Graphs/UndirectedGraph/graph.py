"""
Graph.c / Graph.h ported to Python: an adjacency-matrix based graph.
"""
from __future__ import annotations

import os
import sys
from typing import List, Optional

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
    """
       Memory Layout (emulated with a flat Python list):
                          -----------------------------------------------------------
        pAdjMatrix ---->  Element(0, 0),   Element(0, 1),    ...,       Element(0, n-1),     // each row has n elements
                          Element(1, 0),   Element(1, 1),    ...,       Element(1, n-1),

                          .....                            Element(u, v)     ...             // (n * u + v) elements away from Element(0, 0)

                          Element(n-1, 0), Element(n-1, 1),  ...,       Element(n-1, n-1)
                          -----------------------------------------------------------
                                      Adjacency Matrix

       Memory Layout
                        ---------------------------
                        pNodes[n-1]


                        pNodes[1]
       pNodes ----->    pNodes[0]
                       ----------------------------
                        GraphNode objects
    """

    def __init__(self, n: int, is_directed: bool) -> None:
        assert n > 0
        self.p_adj_matrix: List[AdjMatrixElementTy] = [0] * (n * n)
        self.p_nodes: List[GraphNode] = [GraphNode() for _ in range(n)]
        # number of nodes
        self.n: int = n
        # whether it is a directed graph
        self.is_directed: bool = is_directed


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
    # In C, free() is needed; in Python, memory is reclaimed by the garbage collector.
    assert p_graph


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
                  visited: Optional[List[int]]) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, False, visited, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


"""
    Dot Files

1.  Directed graph with labels

    digraph OutDirectedGraph {
    "3" -> {"0"} [label="4"]
    "3" -> {"4"} [label="2"]
    "0" -> {"2"} [label="3"]
    "0" -> {"4"} [label="4"]
    "4" -> {"2"} [label="4"]
    "4" -> {"6"} [label="5"]
    "2" -> {"5"} [label="5"]
    "1" -> {"2"} [label="2"]
    "1" -> {"5"} [label="2"]
    "6" -> {"5"} [label="5"]
    "6" -> {"7"} [label="3"]
    }

2. Undirected graph without labels

    graph OutUndirectedGraph {
    "3" -- {"0"}
    "0" -- {"2"}
    "0" -- {"4"}
    "4" -- {"2"}
    "2" -- {"5"}
    "2" -- {"1"}
    "2" -- {"6"}
    "1" -- {"5"}
    "6" -- {"7"}
    }

3.  Once we get a dot file, we can convert it into a png file.

$ dot -T png images/RecursiveDFS_0000.dot -o images/RecursiveDFS_0000.png
"""
def graph2dot(p_graph: Graph, file_path: str, graph_name: str, is_directed_graph: bool,
              display_label: bool, visited: Optional[List[int]], display_visited: bool) -> None:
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
                    dot_file.write(f"\"{p_graph.p_nodes[u].name}\" {edge_connector_str} "
                                   f"{{\"{p_graph.p_nodes[v].name}\"}}")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    dot_file.write("\n")
        #  "0" [color=red]
        # if display_visited and visited:
        #     for i in range(p_graph.n):
        #         if visited[i]:
        #             dot_file.write(f"\"{p_graph.p_nodes[i].name}\" [color=red]\n")
        for i in range(p_graph.n):
            if display_visited and visited and visited[i]:
                dot_file.write(f"\"{p_graph.p_nodes[i].name}\" [color=red]\n")
            else:
                dot_file.write(f"\"{p_graph.p_nodes[i].name}\"\n")
        dot_file.write("}\n")
