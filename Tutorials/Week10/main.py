import inspect
import os
import random
import sys

import maze  # for the exercise call below (uncomment it after completing Q1-Q5)
from maze import explore_maze


def main() -> int:
    # The maze is printed with Unicode arrows; make stdout UTF-8 (like the C version's bytes)
    sys.stdout.reconfigure(encoding="utf-8")
    # C: srandom(time(NULL));
    random.seed()

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")

    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    explore_maze()

    line = inspect.currentframe().f_lineno + 2
    print(f"After completing the code in Q1-Q5 (maze.py), please also uncomment line {line} in main.py:\n")
    # maze.explore_maze_randomly()
    return 0


if __name__ == "__main__":
    main()
