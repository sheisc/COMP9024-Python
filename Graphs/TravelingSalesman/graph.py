"""
Graph.c / Graph.h ported to Python: an adjacency-matrix based undirected graph
and two algorithms for the Traveling Salesman Problem
(brute-force permutation and the nearest-neighbour heuristic).
"""
from __future__ import annotations

import os
import sys
from typing import List, Optional

# INFINITY_VALUE must align with the type of AdjMatrixElementTy (LONG_MAX in C)
INFINITY_VALUE = 2**63 - 1

# Also see INFINITY_VALUE  (typedef long AdjMatrixElementTy;)
AdjMatrixElementTy = int

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


# In C, the dot file used the address of pNodes[u] (&pGraph->pNodes[u]) as the
# unique id of node u.  We emulate it as id(p_graph.p_nodes) + u * sizeof(struct GraphNode).
SIZEOF_GRAPH_NODE = MAX_ID_LEN + 1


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


##################################### TravelingSalesman() ###########################################
img_count = 0


def get_route_length(p_graph: Graph, route: List[int], n: int) -> AdjMatrixElementTy:
    length: AdjMatrixElementTy = 0
    for i in range(n):
        u = route[i]
        v = route[(i + 1) % n]
        val = matrix_element(p_graph, u, v)
        if val == 0:  # not connected
            return INFINITY_VALUE
        else:
            length += val
    return length


def print_current_route(p_graph: Graph, route: List[int], n: int, min_val: AdjMatrixElementTy) -> None:
    print(f"The length of the route is {min_val}: ", end="")
    for i in range(n):
        u = route[i]
        print(f"{p_graph.p_nodes[u].name} -> ", end="")
        if i == n - 1:
            v = route[(i + 1) % n]
            print(f"{p_graph.p_nodes[v].name}\n")


"""
    [left, right]

    p_min_val is a one-element list, emulating the pointer 'AdjMatrixElementTy *pMinVal' in C.
"""
def permute_all_routes(p_graph: Graph, route: List[int], left: int, right: int,
                       min_route: List[int], n: int, p_min_val: List[AdjMatrixElementTy]) -> None:
    global img_count
    if left >= right:
        length = get_route_length(p_graph, route, n)
        # if length != INFINITY_VALUE:
        #     print_current_route(p_graph, route, n, length)
        if length < p_min_val[0]:
            p_min_val[0] = length
            min_route[:] = route[:n]
            print_current_route(p_graph, route, n, length)
            gen_one_image(p_graph, "TravelingSalesman", "images/TravelingSalesman", img_count, None, route)
            img_count += 1
    else:
        for i in range(left, right + 1):
            # Swap(route + left, route + i)
            route[left], route[i] = route[i], route[left]
            permute_all_routes(p_graph, route, left + 1, right, min_route, n, p_min_val)
            route[left], route[i] = route[i], route[left]


def tsp_permute(p_graph: Graph) -> None:
    global img_count
    n = p_graph.n
    route = [u for u in range(n)]
    # uninitialized heap memory in C
    min_route = [0] * n
    min_val = [INFINITY_VALUE]

    permute_all_routes(p_graph, route, 0, n - 1, min_route, n, min_val)

    if min_val[0] != INFINITY_VALUE:
        print("\n\n******** The shortest route found in TspPermute()  ************ \n")
        print_current_route(p_graph, min_route, n, min_val[0])
    else:
        print("\n\nNo route found in TspPermute().\n")

    gen_one_image(p_graph, "TravelingSalesman", "images/TravelingSalesman", img_count, None, min_route)
    img_count += 1


"""
    Starting from node u
"""
def tsp_nearest_neighbour(p_graph: Graph, u: int) -> None:
    global img_count
    assert is_legal_node_num(p_graph, u)
    n = p_graph.n
    visited = [0] * n
    route = [0] * n
    route[0] = u
    visited[u] = 1
    step = 1
    while step < n:
        min_distance = INFINITY_VALUE
        min_node_id = -1
        # find the nearest unvisited neighbour
        for v in range(n):
            if not visited[v]:
                distance = matrix_element(p_graph, u, v)
                if distance != 0 and distance < min_distance:
                    min_node_id = v
                    min_distance = distance
        u = min_node_id
        if min_node_id != -1:
            route[step] = min_node_id
            visited[min_node_id] = 1
        else:
            break
        step += 1
    if step < n:
        print("\n\nNo route found in TspNearestNeighbour().\n")
    else:
        length = get_route_length(p_graph, route, n)
        print(f"\n\n******** The shortest route in TspNearestNeighbour({route[0]}) ************ \n")
        print_current_route(p_graph, route, n, length)
        gen_one_image(p_graph, "TravelingSalesman", "images/TravelingSalesman", img_count, None, route)
        img_count += 1


######################### Graph2Dot() ################################################################

# Based on graph2dot()
def gen_one_image(p_graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: Optional[List[int]], route: Optional[List[int]]) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, True, visited, True, route)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)


# Test whether edge u-->v or v-->u is in the route[]
def is_in_route(u: int, v: int, route: List[int], n: int, is_directed: bool) -> bool:
    for i in range(n):
        u2v = route[i] == u and route[(i + 1) % n] == v
        v2u = route[i] == v and route[(i + 1) % n] == u
        if is_directed and u2v:
            return True
        if not is_directed and (u2v or v2u):
            return True
    return False


def node_addr(p_graph: Graph, u: int) -> str:
    # emulated &(pGraph->pNodes[u])
    return hex(id(p_graph.p_nodes) + u * SIZEOF_GRAPH_NODE)


def graph2dot(p_graph: Graph, file_path: str, graph_name: str, is_directed_graph: bool,
              display_label: bool, visited: Optional[List[int]], display_visited: bool,
              route: Optional[List[int]]) -> None:
    n = p_graph.n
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
                    dot_file.write(f"\"{node_addr(p_graph, u)}\" {edge_connector_str} \"{node_addr(p_graph, v)}\"")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    if route and is_in_route(u, v, route, n, p_graph.is_directed):
                        dot_file.write(" [color=red]")
                    dot_file.write("\n")

        for i in range(p_graph.n):
            if display_visited and visited and visited[i]:
                dot_file.write(f"\"{node_addr(p_graph, i)}\" [label=\"{p_graph.p_nodes[i].name}\"] [color=red]\n")
            else:
                dot_file.write(f"\"{node_addr(p_graph, i)}\" [label=\"{p_graph.p_nodes[i].name}\"] \n")
        dot_file.write("}\n")
