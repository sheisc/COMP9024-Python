"""
    Graph represented by an adjacency matrix (Python port of src/Graph.c / src/Graph.h).
"""
import os

from queue_ import (create_queue, release_queue, queue_enqueue, queue_dequeue,
                    queue_is_empty, print_queue)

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

    graph2dot(graph, dot_file_name, graph_name, graph.is_directed, False, visited, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


"""
    Dot Files

1.  Directed graph with labels

    digraph ShortestGraph {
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

    graph DfsGraph {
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

Week5$ dot -T png images/RecursiveDFS_0000.dot -o images/RecursiveDFS_0000.png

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
                if val:
                    dot_file.write(f"\"{graph.nodes[u].name}\" {edge_connector_str} {{\"{graph.nodes[v].name}\"}}")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    dot_file.write("\n")
        # "0" [color=red]
        for i in range(graph.n):
            if display_visited and visited and visited[i]:
                dot_file.write(f"\"{graph.nodes[i].name}\" [color=red]\n")
            else:
                dot_file.write(f"\"{graph.nodes[i].name}\"\n")
        dot_file.write("}\n")


dfs_image_cnt = 0

# BreadthFirstSearch2() was disabled in the C code with '#if 0'; kept here as a comment.
#
# def breadth_first_search2(graph: Graph, u: int, visited: list[int]) -> None:
#     assert is_legal_node_num(graph, u)
#
#     queue = create_queue()
#
#     queue_enqueue(queue, u)
#     visited[u] = 1
#     while not queue_is_empty(queue):
#         print("\t\t\t", end="")
#         print_queue(queue)
#         cur_node_id = queue_dequeue(queue)
#         print(f"visiting {graph.nodes[cur_node_id].name} ")
#         for v in range(graph.n):
#             if matrix_element(graph, cur_node_id, v) == CONNECTED and not visited[v]:
#                 queue_enqueue(queue, v)
#                 visited[v] = 1
#     print()
#     release_queue(queue)


def breadth_first_search(graph: Graph, u: int, visited: list[int]) -> None:
    global dfs_image_cnt
    assert is_legal_node_num(graph, u)

    queue = create_queue()

    queue_enqueue(queue, u)
    while not queue_is_empty(queue):
        print("\t\t\t", end="")
        print_queue(queue)
        cur_node_id = queue_dequeue(queue)
        if not visited[cur_node_id]:
            visited[cur_node_id] = 1
            print(f"visiting {graph.nodes[cur_node_id].name} ")

            dfs_image_cnt += 1
            if graph.is_directed:
                gen_one_image(graph, "BfsDirected", "images/BfsDirected", dfs_image_cnt, visited)
            else:
                gen_one_image(graph, "BfsUndirected", "images/BfsUndirected", dfs_image_cnt, visited)

            for v in range(graph.n):
                if matrix_element(graph, cur_node_id, v) == CONNECTED and not visited[v]:
                    queue_enqueue(queue, v)
    print()
    release_queue(queue)


def bfs(graph: Graph) -> None:
    global dfs_image_cnt
    visited = [0] * graph.n
    for v in range(graph.n):
        visited[v] = 0

    dfs_image_cnt = 0
    if graph.is_directed:
        gen_one_image(graph, "BfsDirected", "images/BfsDirected", dfs_image_cnt, visited)
    else:
        gen_one_image(graph, "BfsUndirected", "images/BfsUndirected", dfs_image_cnt, visited)

    for u in range(graph.n):
        if not visited[u]:
            print(f"BreadthFirstSearch({u})")
            breadth_first_search(graph, u, visited)
    print()
