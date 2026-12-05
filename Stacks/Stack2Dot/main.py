"""
Python port of src/main.c
"""
import os

from int2str import print_integer


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    x = 20249024

    print_integer(x, 10)
    print_integer(x, 16)
    # print_integer(x, 8)
    # print_integer(x, 2)


if __name__ == "__main__":
    main()
