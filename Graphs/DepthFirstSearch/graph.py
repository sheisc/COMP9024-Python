"""
    Graph represented by an adjacency matrix (Python port of src/Graph.c / src/Graph.h).
"""
import os

# AdjMatrixElementTy is a 'long' in C; in Python it is simply an int.
AdjMatrixElementTy = int

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


# Storing information of a graph node
class GraphNode:
    def __init__(self) -> None:
        self.name: str = ""
        self.onstack: int = 0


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


#////////////////////////////// Depth First Search ///////////////////////////////////////

dfs_image_cnt = 0


def depth_first_search(graph: Graph, u: int, visited: list[int]) -> None:
    global dfs_image_cnt
    visited[u] = 1
    graph.nodes[u].onstack = 1
    print(f"visiting {graph.nodes[u].name}")

    dfs_image_cnt += 1

    if graph.is_directed:
        gen_one_image(graph, "DfsDirected", "images/DfsDirected", dfs_image_cnt, visited)
    else:
        gen_one_image(graph, "DfsUndirected", "images/DfsUndirected", dfs_image_cnt, visited)

    # recursively visit the adjacent nodes of u, if they have not been visited yet
    for v in range(graph.n):
        if matrix_element(graph, u, v) == CONNECTED and not visited[v]:
            depth_first_search(graph, v, visited)
    graph.nodes[u].onstack = 0


def recursive_dfs(graph: Graph) -> None:
    global dfs_image_cnt
    visited = [0] * graph.n
    for v in range(graph.n):
        visited[v] = 0
        graph.nodes[v].onstack = 0

    dfs_image_cnt = 0

    if graph.is_directed:
        gen_one_image(graph, "DfsDirected", "images/DfsDirected", dfs_image_cnt, visited)
    else:
        gen_one_image(graph, "DfsUndirected", "images/DfsUndirected", dfs_image_cnt, visited)

    for u in range(graph.n):
        if not visited[u]:
            depth_first_search(graph, u, visited)
    print()


#////////////////////////////// Graph2Dot (for visualizing the algorithm) ///////////////////////////////////////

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
                if val:
                    dot_file.write(f"\"{graph.nodes[u].name}\" {edge_connector_str} {{\"{graph.nodes[v].name}\"}}")
                    if display_label:
                        dot_file.write(f" [label=\"{val}\"]")
                    dot_file.write("\n")
        for i in range(graph.n):
            if display_visited and visited and visited[i]:
                if graph.nodes[i].onstack:
                    dot_file.write(f"\"{graph.nodes[i].name}\" [color=red] [shape=box]\n")
                else:
                    dot_file.write(f"\"{graph.nodes[i].name}\" [color=red]\n")
            else:
                if graph.nodes[i].onstack:
                    dot_file.write(f"\"{graph.nodes[i].name}\"  [shape=box]\n")
                else:
                    dot_file.write(f"\"{graph.nodes[i].name}\"\n")
        dot_file.write("}\n")


def gen_one_image(graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: list[int] | None) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    graph2dot(graph, dot_file_name, graph_name, graph.is_directed, False, visited, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
