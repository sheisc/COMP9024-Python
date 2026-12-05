"""
Python port of src/main.c
"""
import inspect
import os
import random
import sys
import time

from maze import explore_maze, explore_maze_randomly  # noqa: F401


def main() -> None:
    # like srandom(time(NULL)) in C
    random.seed(int(time.time()))

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")

    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    explore_maze()
    # flush before printing more, keeps the order with os.system() output
    sys.stdout.flush()

    line = inspect.currentframe().f_lineno + 2
    print(f"After completing the code in Q1-Q5 (maze.py), please also uncomment line {line} in {os.path.basename(__file__)}:\n")
    # explore_maze_randomly()


if __name__ == "__main__":
    main()
