"""Counting the combinations of coins (unbounded knapsack) with dynamic programming.

Python port of src/Knapsack.c and src/Knapsack.h.

In C, the dpTable is a one-dimensional array of (numOfItems + 1) * (capacity + 1) elements,
accessed via the macro DpTableElement(pKnapsack, i, j).
Here we simply use a list of lists: pk.dp_table[i][j].
"""
from dataclasses import dataclass, field

KNAPSACK_INVALID_VALUE = -1


@dataclass
class KnapsackInfo:
    values: list[int]
    weights: list[int]
    num_of_items: int
    capacity: int
    dp_table: list[list[int]] = field(default_factory=list)
    # for visualizing the algorithm
    visited: list[list[int]] = field(default_factory=list)


# r is the row number in the dpTable, from 0 to n
def item_value(pk: KnapsackInfo, r: int) -> int:
    return pk.values[r - 1]


# r is the row number in the dpTable, from 0 to n
def item_weight(pk: KnapsackInfo, r: int) -> int:
    return pk.weights[r - 1]


def visit_choice_dag(pk: KnapsackInfo, row: int, col: int, choices: list[int], count: int) -> None:
    """
    The parameter 'count' represents the current index for appending an item in choices[].
    """
    if col == 0:
        # leaf node
        print("Choices: ", end="")
        for i in range(count):
            print(f"{choices[i]} ", end="")
        print()
        return
    else:
        k = col - item_weight(pk, row)
        if k >= 0 and pk.dp_table[row][k] > 0:
            choices[count] = item_weight(pk, row)
            # count + 1:  the item included
            visit_choice_dag(pk, row, k, choices, count + 1)

        if row - 1 >= 0 and pk.dp_table[row - 1][col] > 0:
            # count: the item excluded
            visit_choice_dag(pk, row - 1, col, choices, count)


def print_all_choices(pk: KnapsackInfo, row: int, col: int) -> None:
    capacity = pk.capacity
    # FIXME:
    choices = [0] * (capacity + 1)
    visit_choice_dag(pk, row, col, choices, 0)


def create_knapsack_info(values: list[int], weights: list[int], numb_of_items: int, capacity: int) -> KnapsackInfo:
    pk = KnapsackInfo(values=list(values[:numb_of_items]),
                      weights=list(weights[:numb_of_items]),
                      num_of_items=numb_of_items,
                      capacity=capacity)
    pk.dp_table = [[KNAPSACK_INVALID_VALUE] * (capacity + 1) for _ in range(numb_of_items + 1)]
    pk.visited = [[0] * (capacity + 1) for _ in range(numb_of_items + 1)]
    return pk


def print_knapsack(pk: KnapsackInfo, row: int, col: int) -> None:
    print(f"{'weights':>9}{'values':>9}{'item':>9}", end="")
    for j in range(pk.capacity + 1):
        print(f"{j:9d}", end="")
    print()

    for i in range(pk.num_of_items + 1):
        if i != 0:
            print(f"{item_weight(pk, i):9d}{item_value(pk, i):9d}{i:9d}", end="")
        else:
            print(f"{' ':>9}{' ':>9}{' ':>9}", end="")
        for j in range(pk.capacity + 1):
            print(f"{pk.dp_table[i][j]:9d}", end="")
        print()
    print()

    print_all_choices(pk, row, col)


def release_knapsack_info(pk: KnapsackInfo) -> None:
    # Nothing to free in Python: the garbage collector reclaims the memory.
    pass


def solve_knapsack_mem(pk: KnapsackInfo, n: int, cap: int) -> int:
    """
    Top-down.

    Memorize the solutions for the solved sub-problems.
    """
    assert 0 <= n <= pk.num_of_items and 0 <= cap <= pk.capacity

    if pk.dp_table[n][cap] != KNAPSACK_INVALID_VALUE:
        return pk.dp_table[n][cap]

    if cap == 0:
        pk.dp_table[n][cap] = 1
    elif n == 0:
        pk.dp_table[n][cap] = 0
    elif item_weight(pk, n) > cap:
        pk.dp_table[n][cap] = solve_knapsack_mem(pk, n - 1, cap)
    else:
        k = cap - item_weight(pk, n)
        included = solve_knapsack_mem(pk, n, k)
        excluded = solve_knapsack_mem(pk, n - 1, cap)
        pk.dp_table[n][cap] = included + excluded
    return pk.dp_table[n][cap]


def solve_knapsack_tabulation(pk: KnapsackInfo, n: int, cap: int) -> int:
    """
    Bottom-up.
    """
    assert 0 <= n <= pk.num_of_items and 0 <= cap <= pk.capacity

    if pk.dp_table[n][cap] != KNAPSACK_INVALID_VALUE:
        return pk.dp_table[n][cap]

    # row 0
    for col in range(1, pk.capacity + 1):
        pk.dp_table[0][col] = 0
    # col 0
    for row in range(pk.num_of_items + 1):
        pk.dp_table[row][0] = 1
    # other rows
    for row in range(1, pk.num_of_items + 1):
        for col in range(1, pk.capacity + 1):
            if col < item_weight(pk, row):
                pk.dp_table[row][col] = pk.dp_table[row - 1][col]
            else:
                k = col - item_weight(pk, row)
                included = pk.dp_table[row][k]
                excluded = pk.dp_table[row - 1][col]
                pk.dp_table[row][col] = included + excluded
    return pk.dp_table[n][cap]
