"""
Python port of src/Graph.c / src/Graph.h  (adjacency matrix + randomised topological sort)
"""
import os
import random
from typing import Optional

from our_queue import create_queue, release_queue, queue_enqueue, queue_dequeue, queue_is_empty  # our_queue.py <- src/Queue.c (named so it does not shadow the standard "queue" module)

CONNECTED = 1

# Max length of an identifier (e.g., a graph node's name)
MAX_ID_LEN = 127


class GraphNode:
    """Storing information of a graph node"""

    def __init__(self) -> None:
        self.name: str = ""
        # for topological sorting
        self.in_degree: int = 0


class Graph:
    def __init__(self, n: int, is_directed: int) -> None:
        #  Memory Layout (a flat list, like the heap array in C):
        #                    -----------------------------------------------------------
        #  pAdjMatrix ---->  Element(0, 0),   Element(0, 1),    ...,       Element(0, n-1),     // each row has n elements
        #                    Element(1, 0),   Element(1, 1),    ...,       Element(1, n-1),
        #
        #                    .....                            Element(u, v)     ...             // (n * u + v) elements away from Element(0, 0)
        #
        #                    Element(n-1, 0), Element(n-1, 1),  ...,       Element(n-1, n-1)
        #                    -----------------------------------------------------------
        #                                Adjacency Matrix
        self.p_adj_matrix: list[int] = [0] * (n * n)
        self.p_nodes: list[GraphNode] = [GraphNode() for _ in range(n)]
        # number of nodes
        self.n: int = n
        # whether it is a directed graph
        self.is_directed: int = is_directed


# 0 <= u < n,  0 <= v < n
# Element(u, v) is (n * u + v) elements away from Element(0, 0)
def matrix_element(p_graph: Graph, u: int, v: int) -> int:
    return p_graph.p_adj_matrix[p_graph.n * u + v]


def set_matrix_element(p_graph: Graph, u: int, v: int, val: int) -> None:
    p_graph.p_adj_matrix[p_graph.n * u + v] = val


def create_graph(n: int, is_directed: int) -> Graph:
    """Create a graph which can contain n nodes"""
    assert n > 0
    return Graph(n, is_directed)


def release_graph(p_graph: Graph) -> None:
    assert p_graph
    p_graph.p_nodes = []
    p_graph.p_adj_matrix = []


def _is_legal_node_num(p_graph: Graph, u: int) -> bool:
    return (u >= 0) and (u < p_graph.n)


def graph_add_undirected_edge(p_graph: Graph, u: int, v: int, val: int) -> None:
    """Add an undirected edge between u and v"""
    if _is_legal_node_num(p_graph, u) and _is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)
        set_matrix_element(p_graph, v, u, val)


def graph_add_directed_edge(p_graph: Graph, u: int, v: int, val: int) -> None:
    """Add a directed edge from u to v"""
    if _is_legal_node_num(p_graph, u) and _is_legal_node_num(p_graph, v):
        set_matrix_element(p_graph, u, v, val)


def graph_add_edge(p_graph: Graph, u: int, v: int, val: int) -> None:
    """Add a directed edge from u to v, or an undirected edge between u and v"""
    if p_graph.is_directed:
        graph_add_directed_edge(p_graph, u, v, val)
    else:
        graph_add_undirected_edge(p_graph, u, v, val)


def graph_add_node(p_graph: Graph, u: int, name: str) -> None:
    if _is_legal_node_num(p_graph, u):
        # snprintf(..., MAX_ID_LEN, ...) keeps at most MAX_ID_LEN - 1 characters
        p_graph.p_nodes[u].name = name[:MAX_ID_LEN - 1]


# for debugging
def print_graph(p_graph: Graph) -> None:
    print("**********  The Adjacency Matrix ************* ")
    for u in range(p_graph.n):
        for v in range(p_graph.n):
            print("%d " % matrix_element(p_graph, u, v), end="")
        print()
    print("\n****** Graph Nodes ********")
    for u in range(p_graph.n):
        print("Graph Node %d: %s" % (u, p_graph.p_nodes[u].name))
    print()


def gen_one_image(p_graph: Graph, graph_name: str, file_name: str, seq_no: int,
                  visited: Optional[list[int]]) -> None:
    dot_file_name = "%s_%04d.dot" % (file_name, seq_no)
    png_file_name = "%s_%04d.png" % (file_name, seq_no)

    graph_to_dot(p_graph, dot_file_name, graph_name, p_graph.is_directed, 0, visited, 1)

    command = "dot -T png %s -o %s" % (dot_file_name, png_file_name)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)


#
# digraph topoSort {
# "Job 0_In=0" -> {"Job 2_In=0"} [style=invis]
# "Job 0_In=0" -> {"Job 3_In=0"} [style=invis]
# ...
# "Job 4_In=0" -> {"Job 8_In=3"} [style=invis]
# "Job 5_In=0" -> {"Job 8_In=3"}
# "Job 6_In=0" -> {"Job 8_In=3"}
# "Job 7_In=0" -> {"Job 8_In=3"}
# "Job 0_In=0" [color=red]
# ...
# "Job 4_In=0" [color=red]
# "Job 5_In=0"
# "Job 6_In=0"
# "Job 7_In=0"
# "Job 8_In=3"
# }
#
def graph_to_dot(p_graph: Graph,
                 file_path: str,
                 graph_name: str,
                 is_directed_graph: int,
                 display_label: int,
                 visited: Optional[list[int]],
                 display_visited: int) -> None:
    # FIXME:  check sanity of the parameters.
    with open(file_path, "w") as dot_file:
        if is_directed_graph:
            edge_connector_str = "->"
            dot_file.write("digraph %s {\n" % graph_name)
        else:
            edge_connector_str = "--"
            dot_file.write("graph %s {\n" % graph_name)

        nodes = p_graph.p_nodes
        for u in range(p_graph.n):
            v_start = u
            if is_directed_graph:
                v_start = 0
            for v in range(v_start, p_graph.n):
                val = matrix_element(p_graph, u, v)
                if val:
                    edge_style_str = ""
                    if visited and visited[u]:
                        edge_style_str = "[style=invis]"
                    dot_file.write("\"%s_In=%d\" %s {\"%s_In=%d\"} %s" %
                                   (nodes[u].name, nodes[u].in_degree,
                                    edge_connector_str,
                                    nodes[v].name, nodes[v].in_degree,
                                    edge_style_str))
                    if display_label:
                        dot_file.write(" [label=\"%d\"]" % val)
                    dot_file.write("\n")
        # "0" [color=red]
        for i in range(p_graph.n):
            if display_visited and visited and visited[i]:
                dot_file.write("\"%s_In=%d\" [color=red]\n" % (nodes[i].name, nodes[i].in_degree))
            else:
                dot_file.write("\"%s_In=%d\"\n" % (nodes[i].name, nodes[i].in_degree))
        dot_file.write("}\n")


ILLEGAL_NODE_ID = -1


def _enqueue_node_ids(node_ids: list[int], count: int, p_queue, randomly: int) -> None:
    if randomly:
        n = 0
        while n < count:
            x = random.getrandbits(31)   # like random() in C: a non-negative 31-bit integer
            x %= count
            # If node_ids[x] has not been processed yet
            if node_ids[x] != ILLEGAL_NODE_ID:
                queue_enqueue(p_queue, node_ids[x])
                node_ids[x] = ILLEGAL_NODE_ID
                n += 1
    else:
        for i in range(count):
            queue_enqueue(p_queue, node_ids[i])


def get_in_degree(p_graph: Graph, v: int) -> int:
    assert _is_legal_node_num(p_graph, v)
    in_degree = 0
    for u in range(p_graph.n):
        if matrix_element(p_graph, u, v):
            in_degree += 1
    return in_degree


topo_image_cnt = 0


def topological_sort(p_graph: Graph) -> None:
    global topo_image_cnt
    visited = [0] * p_graph.n
    node_ids = [0] * p_graph.n

    for v in range(p_graph.n):
        p_graph.p_nodes[v].in_degree = get_in_degree(p_graph, v)
        visited[v] = 0

    topo_image_cnt += 1
    gen_one_image(p_graph, "TopologicalSort", "images/TopologicalSort", topo_image_cnt, visited)

    p_queue = create_queue()

    # number of nodes waiting to be enqueued
    waiting_count = 0
    for v in range(p_graph.n):
        if p_graph.p_nodes[v].in_degree == 0:
            # Start from the nodes that don't have any predecessor
            node_ids[waiting_count] = v
            waiting_count += 1
    # enqueue node ids randomly
    _enqueue_node_ids(node_ids, waiting_count, p_queue, 1)

    # the number of nodes in the topological order list
    sorted_nodes_count = 0
    while not queue_is_empty(p_queue):
        u = queue_dequeue(p_queue)
        print(p_graph.p_nodes[u].name, flush=True)

        waiting_count = 0
        for v in range(p_graph.n):
            if matrix_element(p_graph, u, v):
                p_graph.p_nodes[v].in_degree -= 1
                # When in_degree is 0, it means all its predecessors have been visited
                if p_graph.p_nodes[v].in_degree == 0:
                    node_ids[waiting_count] = v
                    waiting_count += 1
        # enqueue node ids randomly
        _enqueue_node_ids(node_ids, waiting_count, p_queue, 1)
        sorted_nodes_count += 1
        # Generate the image
        visited[u] = 1
        topo_image_cnt += 1
        gen_one_image(p_graph, "TopologicalSort", "images/TopologicalSort", topo_image_cnt, visited)

    if sorted_nodes_count != p_graph.n:
        print("\n\nThe graph is cyclic.\n")

    release_queue(p_queue)
