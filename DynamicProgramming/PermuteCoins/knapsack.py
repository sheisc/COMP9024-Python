"""Counting the permutations of coins with dynamic programming.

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
        for item in range(1, row + 1):
            k = col - item_weight(pk, item)
            if k >= 0 and pk.dp_table[row][k] > 0:
                choices[count] = item_weight(pk, item)
                visit_choice_dag(pk, row, k, choices, count + 1)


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

    When cap < 0:
        return 0;
    """
    #
    assert 0 <= n <= pk.num_of_items and cap <= pk.capacity

    if cap < 0:
        return 0

    if pk.dp_table[n][cap] != KNAPSACK_INVALID_VALUE:
        return pk.dp_table[n][cap]

    if cap == 0:
        pk.dp_table[n][cap] = 1
    elif n == 0:
        pk.dp_table[n][cap] = 0
    else:
        total = 0
        for row in range(1, n + 1):
            total += solve_knapsack_mem(pk, n, cap - item_weight(pk, row))
        pk.dp_table[n][cap] = total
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
            """
                (1) row == 1, {item1} used

                    dp_table[row][col] = dp_table[row][col - item_weight(item1)]

                (2) row == 2, {item1, item2} used

                    dp_table[row][col] = dp_table[row][col - item_weight(item1)]
                                         +
                                         dp_table[row][col - item_weight(item2)]

                (3) row == 3, {item1, item2, item3} used

                    dp_table[row][col] = dp_table[row][col - item_weight(item1)]
                                         +
                                         dp_table[row][col - item_weight(item2)]
                                         +
                                         dp_table[row][col - item_weight(item3)]
            """
            total = 0
            for item in range(1, row + 1):
                k = col - item_weight(pk, item)
                if k >= 0:
                    total += pk.dp_table[row][k]
            pk.dp_table[row][col] = total
    return pk.dp_table[n][cap]
