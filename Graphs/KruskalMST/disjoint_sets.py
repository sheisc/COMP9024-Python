"""
Disjoint sets (union-find), Python port of DisjointSets.c / DisjointSets.h.

    disjoint_sets_union(djs, 0, 2)

    disjoint_sets_union(djs, 4, 2)

    disjoint_sets_union(djs, 3, 1)

       2              1
      /  \\           /
     0    4         3
"""
from __future__ import annotations

import os
import sys
from typing import List

# See AdjMatrixElementTy in graph.py  (typedef long DJSET_INT_T;)
DjsetIntTy = int

# In C, the dot file used the address of parents[i] (&djs->parents[i]) as the
# unique id of node i.  Python has no such addresses, so we emulate them as
# id(djs.parents) + i * sizeof(long).
SIZEOF_LONG = 8


class DisjointSets:
    def __init__(self, n: DjsetIntTy) -> None:
        # total number of nodes
        self.n: DjsetIntTy = n
        """
            If parents[i] == i,
                node i is the representative of a disjoint set.

            parents is a list; node parents[i] is the parent of node i
        """
        self.parents: List[DjsetIntTy] = [i for i in range(n)]
        """
            When parents[i] == i,
                ranks[i] is approximately the height of the tree (representing a disjoint set).
            Due to path compression in find(), the height is not precise enough.
            That is why it is named as rank, rather than height.
        """
        self.ranks: List[DjsetIntTy] = [1] * n


"""
    Create disjoint sets which contain n node ids.
    At the beginning, there are n disjoint sets, where parents[i] is initialized with i.
    The rank of each disjoint set is set to be 1.
"""
def create_disjoint_sets(n: DjsetIntTy) -> DisjointSets:
    return DisjointSets(n)


"""
    Release the space (done by Python's garbage collector).
"""
def release_disjoint_sets(djs: DisjointSets) -> None:
    pass


"""
    Return the representative of the set containing node i.
"""
def disjoint_sets_find(djs: DisjointSets, i: DjsetIntTy) -> DjsetIntTy:
    assert djs
    if djs.parents[i] == i:
        return i
    else:
        rep = disjoint_sets_find(djs, djs.parents[i])
        # path compression
        djs.parents[i] = rep
        return rep


"""
    If x and y are in two disjoint sets,
        merge the two disjoint sets into one.
"""
def disjoint_sets_union(djs: DisjointSets, x: DjsetIntTy, y: DjsetIntTy) -> None:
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


############################## DisjointSets2Dot (for visualizing the algorithm) ##############################

def _addr(djs: DisjointSets, i: int) -> str:
    # emulated &(djs->parents[i])
    return hex(id(djs.parents) + i * SIZEOF_LONG)


"""
    Dot Files
"""
def disjoint_sets2dot(djs: DisjointSets, file_path: str, graph_name: str,
                      display_visited: bool) -> None:
    try:
        dot_file = open(file_path, "w")
    except OSError:
        return
    with dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")
        # dot_file.write("rankdir=\"LR\";\n")
        i = 0
        while i < djs.n:
            if djs.parents[i] != i:
                # one edge
                dot_file.write(f"\"{_addr(djs, i)}\" -> \"{_addr(djs, djs.parents[i])}\" \n")
            # one node
            dot_file.write(f"\"{_addr(djs, i)}\" [label=\"i={i}_r={djs.ranks[i]}\"] [shape=box]\n")
            i += 1
        dot_file.write("}\n")


def disjoint_sets_gen_one_image(djs: DisjointSets, graph_name: str, file_name: str,
                                seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    disjoint_sets2dot(djs, dot_file_name, graph_name, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    sys.stdout.flush()
    os.system(command)
