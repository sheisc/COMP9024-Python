"""Python port of src/main.c (counting the combinations of coins)."""
import os
from typing import Callable

from knapsack import (KnapsackInfo, create_knapsack_info, print_knapsack, release_knapsack_info,
                      solve_knapsack_mem, solve_knapsack_tabulation)
from knapsack2dot import knapsack_gen_one_image

KnapsackSolveFptrTy = Callable[[KnapsackInfo, int, int], int]

# C: 'static long imgCount' inside TestKnapsackSolver()
img_count = 0


def test_knapsack_solver(values: list[int], weights: list[int], n: int, capacity: int,
                         knapsack_solve: KnapsackSolveFptrTy, row: int, col: int) -> None:
    global img_count
    pk = create_knapsack_info(values, weights, n, capacity)
    # query
    print(f"\nKnapsack() = {knapsack_solve(pk, row, col)} \n")
    print_knapsack(pk, row, col)

    knapsack_gen_one_image("Coins", "images/Coins", img_count, pk, row, col)
    img_count += 1

    release_knapsack_info(pk)


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    values = [2, 3, 5]
    # weights = [2, 3, 5]

    # Subset sum
    # values = [5, 7, 8, 9]
    # weights = [5, 7, 8, 9]

    n = len(values)
    capacity = 10
    # 0 <= row <= n, 0 <= col <= capacity
    row = n
    col = capacity

    # Bottom up
    test_knapsack_solver(values, values, n, capacity, solve_knapsack_tabulation, row, col)
    # Top down
    test_knapsack_solver(values, values, n, capacity, solve_knapsack_mem, row, col)


if __name__ == "__main__":
    main()
