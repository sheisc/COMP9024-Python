"""
Python port of src/Int2Str.c / src/Int2Str.h
"""
from stack import (create_stack, release_stack, stack_push, stack_pop,
                   stack_is_empty, stack_gen_one_image)


def _print_prefix(base: int) -> None:
    """
    Print the prefix

    0x
        hex
    0b
        bin
    0o
        oct
    """
    if base != 10:
        if base == 2:      # 0b
            print("0b", end="")
        elif base == 8:    # 0o
            print("0o", end="")
        elif base == 16:   # 0x
            print("0x", end="")


img_count = 0


def print_integer(x: int, base: int) -> None:
    """
    Print the hexadecimal/decimal/octal/binary representation (specified by base) of an integer x.

    @x
        the integer to be printed
    @base
        2, 8, 10, 16

    Similar with the following python code.

        >>> x = 20249024
        >>> hex(x)
        '0x134f9c0'
        >>> oct(x)
        '0o115174700'
        >>> bin(x)
        '0b1001101001111100111000000'
    """
    global img_count
    p_stack = create_stack()

    x = x if x >= 0 else -x
    base = base if base >= 0 else -base

    print("------------- x = %d, base = %d -------------\n" % (x, base))

    stack_gen_one_image(p_stack, "Stack", "images/Stack", img_count)
    img_count += 1
    # push the remainders onto the stack
    while x != 0:
        r = x % base
        x = x // base
        print("push %d" % r)
        stack_push(p_stack, r)
        stack_gen_one_image(p_stack, "Stack", "images/Stack", img_count)
        img_count += 1

    print("\n\nAfter popping (First In Last Out):\n")
    _print_prefix(base)
    # output the remainders in the FILO order
    while not stack_is_empty(p_stack):
        r = stack_pop(p_stack)
        stack_gen_one_image(p_stack, "Stack", "images/Stack", img_count)
        img_count += 1

        # see https://www.asciitable.com/
        if r <= 9:
            # 1 --> '1' (0x31, 49); ...
            # 1 + 48 == 49
            print(chr(r + 48), end="")
        elif r <= 15:
            # 10 --> 'A' (0x41, 65);  11 --> 'B', ...
            # 10 + 55 == 65
            print(chr(r + 55), end="")
        else:
            # unknown base
            print("?", end="")
    release_stack(p_stack)
    print()
