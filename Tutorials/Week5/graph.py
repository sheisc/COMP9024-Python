"""A graph based on an adjacency matrix (Python port of src/Graph.c / Graph.h)."""
from __future__ import annotations

import os

from stack import (STACK_ITEM_T, create_stack, print_stack, release_stack,
                   stack_is_empty, stack_pop, stack_push)

# typedef long AdjMatrixElementTy;
AdjMatrixElementTy = int

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


# Storing information of a graph node
class GraphNode:
    def __init__(self) -> None:
        self.name: str = ""
        self.onstack: bool = False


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

    graph2dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, False, visited, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


# The C version disables non_recursive_dfs() with "#if 0".
# Here it is kept as an unused string literal; complete Q1-Q5 and turn it into code.
"""
    Please complete the code in Q1-Q5:

    Q1:  create a data stack
    Q2:  push u onto the data stack
    Q3:  test whether the data stack is empty
    Q4:  push v onto the data stack
    Q5:  free the heap space occupied by the data stack

_non_recursive_dfs_cnt = 0

def non_recursive_dfs(p_graph: Graph, u: int) -> None:
    global _non_recursive_dfs_cnt
    assert _is_legal_node_num(p_graph, u)

    visited = [0] * p_graph.n
    p_stack = ______Q1______
    assert p_stack

    gen_one_image(p_graph, "dfs", "images/NonRecursiveDFS", _non_recursive_dfs_cnt, visited)
    print(f"\\n\\t\\t\\t\\tpush {u}")
    ______Q2______

    while ______Q3______:
        print()
        print_stack(p_stack)
        cur_node_id = stack_pop(p_stack)
        print(f"\\t\\t\\t\\tpop {cur_node_id}")
        if not visited[cur_node_id]:
            visited[cur_node_id] = 1
            print(f"\\t\\t\\t\\t\\t\\tvisiting {p_graph.p_nodes[cur_node_id].name}")

            _non_recursive_dfs_cnt += 1
            gen_one_image(p_graph, "dfs", "images/NonRecursiveDFS", _non_recursive_dfs_cnt, visited)

            # for v in range(p_graph.n):
            for v in range(p_graph.n - 1, -1, -1):
                if matrix_element(p_graph, cur_node_id, v) == CONNECTED and not visited[v]:
                    ______Q4______
                    print(f"\\t\\t\\t\\tpush {v}")
    print()
    ______Q5______
"""

# C: "static long i" inside DepthFirstSearch()
_dfs_image_no = 0


def _depth_first_search(p_graph: Graph, u: int, visited: list[int]) -> None:
    global _dfs_image_no
    visited[u] = 1
    p_graph.p_nodes[u].onstack = True
    print(f"visiting {p_graph.p_nodes[u].name}")

    _dfs_image_no += 1
    gen_one_image(p_graph, "dfs", "images/RecursiveDFS", _dfs_image_no, visited)

    # recursively visit the adjacent nodes of u, if they have not been visited yet
    for v in range(p_graph.n):
        if matrix_element(p_graph, u, v) == CONNECTED and not visited[v]:
            _depth_first_search(p_graph, v, visited)
    p_graph.p_nodes[u].onstack = False


def recursive_dfs(p_graph: Graph, u: int) -> None:
    visited = [0] * p_graph.n
    for v in range(p_graph.n):
        p_graph.p_nodes[v].onstack = False
    gen_one_image(p_graph, "dfs", "images/RecursiveDFS", 0, visited)
    _depth_first_search(p_graph, u, visited)
    print()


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

Week5$ dot -T png images/RecursiveDFS_0000.dot -o images/RecursiveDFS_0000.png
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
                    dot_file.write(f'"{p_graph.p_nodes[u].name}" {edge_connector_str} '
                                   f'{{"{p_graph.p_nodes[v].name}"}}')
                    if display_label:
                        dot_file.write(f' [label="{val}"]')
                    dot_file.write("\n")

        # "0" [color=red]
        for i in range(p_graph.n):
            name = p_graph.p_nodes[i].name
            if display_visited and visited and visited[i]:
                if p_graph.p_nodes[i].onstack:
                    dot_file.write(f'"{name}" [color=red] [shape=box]\n')
                else:
                    dot_file.write(f'"{name}" [color=red]\n')
            else:
                if p_graph.p_nodes[i].onstack:
                    dot_file.write(f'"{name}"  [shape=box]\n')
                else:
                    dot_file.write(f'"{name}"\n')

        dot_file.write("}\n")
