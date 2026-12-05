"""Disjoint Sets (Union-Find).

Python port of src/DisjointSets.c and src/DisjointSets.h.
"""
import os

# C: typedef long DJSET_INT_T;
DJSET_INT_T = int

# C: sizeof(DJSET_INT_T), used to emulate the address &parents[i] in the dot files
_SIZEOF_DJSET_INT_T = 8


class DisjointSets:
    """
    disjoint_sets_union(djs, 0, 2)

    disjoint_sets_union(djs, 4, 2)

    disjoint_sets_union(djs, 3, 1)

       2              1
      /  \\           /
     0    4         3
    """

    def __init__(self, n: DJSET_INT_T) -> None:
        # If parents[i] == i,
        #     node i is the representative of a disjoint set.
        #
        # node parents[i] is the parent of node i
        self.parents: list[DJSET_INT_T] = [0] * n
        # When parents[i] == i,
        #     ranks[i] is approximately the height of the tree (representing a disjoint set).
        # Due to path compression in find(), the height is not precise enough.
        # That is why it is named as rank, rather than height.
        self.ranks: list[DJSET_INT_T] = [0] * n
        # total number of nodes
        self.n: DJSET_INT_T = n


def create_disjoint_sets(n: DJSET_INT_T) -> DisjointSets:
    """
    Create disjoint sets which contain n node ids.
    At the beginning, there are n disjoint sets, where parents[i] is initialized with i.
    The rank of each disjoint set is set to be 1.
    """
    djs = DisjointSets(n)
    for i in range(n):
        djs.parents[i] = i
        djs.ranks[i] = 1
    return djs


def release_disjoint_sets(djs: DisjointSets) -> None:
    """
    Release the heap space (nothing to do in Python, the garbage collector does it).
    """
    pass


def disjoint_sets_find(djs: DisjointSets, i: DJSET_INT_T) -> DJSET_INT_T:
    """
    Return the representative of the set containing node i.
    """
    assert djs

    if djs.parents[i] == i:
        return i
    else:
        rep = disjoint_sets_find(djs, djs.parents[i])
        # path compression
        djs.parents[i] = rep
        return rep


def disjoint_sets_union(djs: DisjointSets, x: DJSET_INT_T, y: DJSET_INT_T) -> None:
    """
    If x and y are in two disjoint sets,
        merge the two disjoint sets into one.
    """
    assert djs

    x_rep = disjoint_sets_find(djs, x)
    y_rep = disjoint_sets_find(djs, y)

    if x_rep == y_rep:
        return

    if djs.ranks[x_rep] < djs.ranks[y_rep]:
        djs.parents[x_rep] = y_rep
    elif djs.ranks[x_rep] > djs.ranks[y_rep]:
        djs.parents[y_rep] = x_rep
    else:
        djs.parents[x_rep] = y_rep
        djs.ranks[y_rep] += 1


img_count = 0


def display_disjoint_sets(djs: DisjointSets) -> None:
    global img_count
    disjoint_sets_gen_one_image(djs, "DisjointSets", "images/DisjointSets", img_count)
    img_count += 1


########################### DisjointSets2Dot (for visualizing the algorithm) ###########################

def _addr_of_parent(djs: DisjointSets, i: DJSET_INT_T) -> str:
    """
    Emulate the C address &(djs->parents[i]) used as a node name in the dot file:
    id() of the parents list stands in for the base address of the C array.
    """
    return hex(id(djs.parents) + i * _SIZEOF_DJSET_INT_T)


def disjoint_sets2dot(djs: DisjointSets, file_path: str, graph_name: str, display_visited: int) -> None:
    """
    Dot Files
    """
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")
        # dot_file.write("rankdir=\"LR\";\n")

        i = 0
        while i < djs.n:
            if djs.parents[i] != i:
                # one edge
                dot_file.write(f"\"{_addr_of_parent(djs, i)}\" -> \"{_addr_of_parent(djs, djs.parents[i])}\" \n")
            # one node
            dot_file.write(f"\"{_addr_of_parent(djs, i)}\" [label=\"i={i}_r={djs.ranks[i]}\"] [shape=box]\n")
            i += 1
        dot_file.write("}\n")


def disjoint_sets_gen_one_image(djs: DisjointSets, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    disjoint_sets2dot(djs, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
