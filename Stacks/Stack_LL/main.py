"""
Python port of src/main.c
"""
from int2str import print_integer


def main() -> None:
    x = 20249024

    print_integer(x, 10)
    print_integer(x, 16)
    print_integer(x, 8)
    print_integer(x, 2)


if __name__ == "__main__":
    main()
