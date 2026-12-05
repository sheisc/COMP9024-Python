"""
                Format String (Python port of src/OurPrintf32.c)

    1.  How does a variadic function work
        (see our_printf32_v3(fmt, ...) below)

    2.  The call stack memory layout when calling a variadic function on a 32-bit system

    3.  How to access the unnamed parameters of a variadic function
        (see our_printf_v1(fmt, *args) below)

    Python has no va_list / raw stack access.  The mapping used in this port:

        C                               Python
        ----------------------------    -----------------------------------------
        void f(const char *fmt, ...)    def f(fmt: str, *args)
        va_start(ap, fmt)               ap = iter(args)
        va_arg(ap, int)                 next(ap)
        va_end(ap)                      del ap
        vprintf(fmt, ap)                print(fmt % args, end="")

    OurPrintf32_V3() in C walks the real 32-bit x86 call stack with pointer arithmetic.
    That cannot be done from Python, so here the call stack is EMULATED with a bytearray:
    the caller "pushes" the arguments from right to left into a little-endian byte buffer
    laid out exactly as on 32-bit x86 (cdecl): a 4-byte fmt pointer, 4-byte ints and
    8-byte doubles (only 4-byte aligned).  our_printf32_v3() then reads the arguments
    from that buffer with struct.unpack_from(), i.e., *((int *) ap) and *((double *) ap).
"""
import struct
import sys

# 32-bit x86 (in the C version, this is enabled by "-D ON_A_32_BIT_SYSTEM -m32" in the Makefile).
# Our 32-bit call stack is emulated, so it works everywhere.
ON_A_32_BIT_SYSTEM = True


def c_printf(fmt: str, *args) -> None:
    """printf() + fflush(stdout)"""
    sys.stdout.write(fmt % args)
    # flush the buffered data, for debugging
    sys.stdout.flush()


def our_printf_v1(fmt: str, *args) -> None:
    """
    Use va_start() and va_arg() to access the unnamed parameters of a variadic function in C.

    int printf(const char *format, ...);
    """
    ap = iter(args)                 # va_start(ap, fmt);
    c_printf("OurPrintf_V1(): ")
    k = 0
    while k < len(fmt):
        if fmt[k] == '%':  # %: This is the leading sign that denotes the beginning of the format specifier
            k += 1
            if k < len(fmt) and fmt[k] == 'd':
                val = int(next(ap))         # va_arg(ap, int)
                c_printf("%d", val)
                k += 1
            elif k < len(fmt) and fmt[k] == 'f':
                fval = float(next(ap))      # va_arg(ap, double)
                c_printf("%f", fval)
                k += 1
            else:
                pass  # ...
        else:  # regular character
            c_printf("%c", fmt[k])
            k += 1
    del ap                          # va_end(ap);


def our_printf_v2(fmt: str, *args) -> None:
    """
    Pass a va_list to vprintf()

        int vprintf(const char *format, va_list ap);
    """
    c_printf("OurPrintf_V2(): ")
    c_printf(fmt, *args)            # vprintf(fmt, ap);


############################## Emulated 32-bit call stack ##############################

# A fake address of the format string in the "Global Data Area"
FAKE_FMT_ADDRESS = 0x0804A008


def push_args_32(*args) -> tuple[bytearray, int]:
    """
    Emulate how the caller passes (fmt, a, b, c, d) on 32-bit x86:
    arguments are pushed onto the call stack from right to left,
    so in memory (from low to high address) we get: fmt, a, b, c, d.

    Returns (stack memory, offset of the parameter 'fmt').
    """
    stack = bytearray()
    stack += struct.pack("<I", FAKE_FMT_ADDRESS)      # char *fmt   (4 bytes)
    for arg in args:
        if isinstance(arg, float):
            stack += struct.pack("<d", arg)           # double      (8 bytes)
        else:
            stack += struct.pack("<i", arg)           # int         (4 bytes)
    return stack, 0


SIZEOF_CHAR_PTR = 4   # sizeof(char *) on a 32-bit system
SIZEOF_INT = 4
SIZEOF_DOUBLE = 8


def our_printf32_v3(fmt: str, stack: bytearray, fmt_offset: int) -> None:
    """
    In OurPrintf32_V3(), we do the pointer arithmetic by ourselves on a 32-bit system.
    It is not portable.
    But it can help us get a big picture of what is going on under the hood.

    (Python port: 'stack' is the emulated call stack, 'fmt_offset' plays the role of &fmt.)
    """
    # similar with but not necessarily equal to 'va_list ap';
    ap = fmt_offset + SIZEOF_CHAR_PTR                  # similar with va_start(ap, fmt);
    c_printf("OurPrintf_V3(): ")
    # Now ap points to the unnamed parameters.
    k = 0
    while k < len(fmt):
        if fmt[k] == '%':  # %: This is the leading sign that denotes the beginning of the format specifier
            k += 1
            if k < len(fmt) and fmt[k] == 'd':
                (ival,) = struct.unpack_from("<i", stack, ap)   # similar with va_arg(ap, int)
                ap += SIZEOF_INT
                c_printf("%d", ival)
                k += 1
            elif k < len(fmt) and fmt[k] == 'f':
                (fval,) = struct.unpack_from("<d", stack, ap)   # similar with va_arg(ap, double)
                ap += SIZEOF_DOUBLE
                c_printf("%f", fval)
                k += 1
            else:
                pass  # ...
        else:  # regular character
            c_printf("%c", fmt[k])
            k += 1
    ap = None                                          # similar with va_end(ap)


def main() -> None:
    a = 30
    b = 40
    c = 50
    d = 3.14
    c_printf("a = %d, b = %d, c = %d, d = %f \n", a, b, c, d)
    our_printf_v1("a = %d, b = %d, c = %d, d = %f \n", a, b, c, d)
    our_printf_v2("a = %d, b = %d, c = %d, d = %f \n", a, b, c, d)
    if ON_A_32_BIT_SYSTEM:
        stack, fmt_offset = push_args_32(a, b, c, d)
        our_printf32_v3("a = %d, b = %d, c = %d, d = %f \n", stack, fmt_offset)


if __name__ == "__main__":
    main()
