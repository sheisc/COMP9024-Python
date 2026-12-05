"""Python port of src/main.c (Disjoint Sets)."""
from disjoint_sets import (create_disjoint_sets, display_disjoint_sets, disjoint_sets_find,
                           disjoint_sets_union, release_disjoint_sets)


def test_disjoint_sets() -> None:
    djs = create_disjoint_sets(5)

    display_disjoint_sets(djs)

    disjoint_sets_union(djs, 0, 2)
    display_disjoint_sets(djs)

    disjoint_sets_union(djs, 4, 2)
    display_disjoint_sets(djs)

    disjoint_sets_union(djs, 3, 1)
    display_disjoint_sets(djs)

    disjoint_sets_union(djs, 3, 4)
    display_disjoint_sets(djs)

    rep = disjoint_sets_find(djs, 3)
    display_disjoint_sets(djs)

    print(f"DisjointSetsFind(djs, 3): {rep}")

    release_disjoint_sets(djs)


def main() -> None:
    print("\n########################### TestDisjointSets() ######################\n\n")

    test_disjoint_sets()


if __name__ == "__main__":
    main()
