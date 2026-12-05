"""
Python port of main() in src/OurPrintf32.c

The C program is built with -D ON_A_32_BIT_SYSTEM -m32 by default, so all
three versions are called. The 32-bit call stack used by OurPrintf32_V3()
is emulated with a bytearray (see our_printf32.py).
"""
from our_printf32 import our_printf_v1, our_printf_v2, our_printf32_v3, push_args_32

ON_A_32_BIT_SYSTEM = True


def main() -> None:
    a = 30
    b = 40
    c = 50
    d = 3.14
    fmt = "a = %d, b = %d, c = %d, d = %f \n"
    print("a = %d, b = %d, c = %d, d = %f \n" % (a, b, c, d), end="")
    our_printf_v1(fmt, a, b, c, d)
    our_printf_v2(fmt, a, b, c, d)
    if ON_A_32_BIT_SYSTEM:
        # id(fmt) stands in for the address of the string in the global data area
        stack, fmt_offset = push_args_32(id(fmt) & 0xFFFFFFFF, a, b, c, d)
        our_printf32_v3(fmt, stack, fmt_offset)


if __name__ == "__main__":
    main()
