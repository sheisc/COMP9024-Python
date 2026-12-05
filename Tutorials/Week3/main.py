from int2str import print_integer
from stack import STACK_ITEM_T


def main() -> int:
    x: STACK_ITEM_T = 20249024

    print_integer(x, 10)
    print_integer(x, 16)
    print_integer(x, 8)
    print_integer(x, 2)
    return 0


if __name__ == "__main__":
    main()
