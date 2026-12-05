"""
    Graph represented by an adjacency matrix (Python port of src/Graph.c / src/Graph.h).
"""
import os

from stack import (Stack, create_stack, release_stack, stack_push, stack_pop,
                   print_stack, get_iterator, has_next, next_item)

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


def recursive_dfs(graph: Graph) -> None:
    global dfs_image_cnt
    visited = [0] * graph.n
    for v in range(graph.n):
        visited[v] = 0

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


"""
    if v is already on stack
        return the number of nodes in a cycle
    else
        return 0
 """


def get_num_of_nodes_in_cycle(graph: Graph, v: int, nodes_on_stack: Stack) -> int:
    # Not used now.
    _ = graph
    # number of node in a cycle
    n = 0
    # whether v is on stack
    is_on_stack = False
    # Get an iterator of the stack
    it = get_iterator(nodes_on_stack)

    # visit each element
    while has_next(it):
        node_id = next_item(it)
        n += 1
        if node_id == v:
            is_on_stack = True
            break
            # return n
    if not is_on_stack:
        n = 0
    print(f"\n----- Test whether node {v} is on stack: NumOfNodesInCycle = {n} -----")
    print_stack(nodes_on_stack)
    print("------------------------------------------------------------------\n")
    return n


# STOP_DETECTION_AT_FIRST_CYCLE = True
STOP_DETECTION_AT_FIRST_CYCLE = False

cycles = 0
img_cnt = 0


def print_nodes_in_cycle(graph: Graph, v: int, nodes_on_stack: Stack) -> None:
    global cycles
    # Get an iterator of the stack
    it = get_iterator(nodes_on_stack)

    cycles += 1

    if graph.is_directed:
        print(f"\n\t\t****************** Cycle {cycles} detected (directed) *****************\n\t\t", end="")
    else:
        print(f"\n\t\t****************** Cycle {cycles} detected (undirected) *****************\n\t\t", end="")
    """
        v == 2
        Stack: 6  7  4  2  0

        Nodes in a cycle:
        6 7 4 2

     """
    print_stack(nodes_on_stack)
    print(f"\t\tnode {v} is on stack")
    print("\t\tNodes in a cycle: \n\t\t", end="")
    # visit each element
    while has_next(it):
        node_id = next_item(it)
        print(f"{node_id} ", end="")
        if node_id == v:
            break
    print("\n\t\t****************************************************************")


def detect_cycle(graph: Graph, u: int, visited: list[int], nodes_on_stack: Stack) -> bool:
    global img_cnt
    visited[u] = 1
    graph.nodes[u].onstack = 1
    # Push u onto the data stack
    stack_push(nodes_on_stack, u)

    img_cnt += 1
    if graph.is_directed:
        gen_one_image(graph, "HasCycleDirected", "images/HasCycleDirected", img_cnt, visited)
    else:
        gen_one_image(graph, "HasCycleUndirected", "images/HasCycleUndirected", img_cnt, visited)
    cycle_detected = False

    # recursively visit the adjacent nodes of u, if they have not been visited yet
    for v in range(graph.n):
        if matrix_element(graph, u, v):
            if not visited[v]:
                if detect_cycle(graph, v, visited, nodes_on_stack):
                    cycle_detected = True
                    if STOP_DETECTION_AT_FIRST_CYCLE:
                        break
            else:
                if graph.nodes[v].onstack:
                    nodes_in_cycle = get_num_of_nodes_in_cycle(graph, v, nodes_on_stack)
                    if nodes_in_cycle > 0:
                        if not graph.is_directed:
                            """
                                In an undirected graph,

                                an edge 'n0 -- n2' is represented as two directed edges:

                                    n0 -> n2
                                    n2 -> n0

                                We should not treat n2 -> n0 and n0 -> n2 as a cycle in an undirected edge.
                                So we need to check it here.
                            """
                            if nodes_in_cycle == 2:
                                continue
                        print_nodes_in_cycle(graph, v, nodes_on_stack)
                        cycle_detected = True
                        if STOP_DETECTION_AT_FIRST_CYCLE:
                            break
    stack_pop(nodes_on_stack)
    graph.nodes[u].onstack = 0
    return cycle_detected


def has_cycle(graph: Graph) -> bool:
    global img_cnt, cycles
    cyclic = False
    visited = [0] * graph.n
    nodes_on_stack = create_stack()
    for v in range(graph.n):
        visited[v] = 0
        graph.nodes[v].onstack = 0

    img_cnt = 0
    cycles = 0
    if graph.is_directed:
        gen_one_image(graph, "HasCycleDirected", "images/HasCycleDirected", img_cnt, visited)
    else:
        gen_one_image(graph, "HasCycleUndirected", "images/HasCycleUndirected", img_cnt, visited)

    for u in range(graph.n):
        if not visited[u]:
            if detect_cycle(graph, u, visited, nodes_on_stack):
                cyclic = True
                if STOP_DETECTION_AT_FIRST_CYCLE:
                    break
    # assert stack_is_empty(nodes_on_stack)
    release_stack(nodes_on_stack)
    return cyclic
