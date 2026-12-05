"""
Python port of src/OurPrintf32.c

    C's variadic functions (printf(const char *fmt, ...)) correspond to Python's *args.

    OurPrintf_V1() uses va_start()/va_arg() in C; here we walk over *args with an
    iterator, which plays the role of the 'va_list ap'.

    OurPrintf_V2() passes the va_list to vprintf(); here we pass the tuple args to
    the '%' operator.

    OurPrintf32_V3() does the pointer arithmetic by itself on a 32-bit system in C.
    Python has no raw call stack we can inspect, so we EMULATE the 32-bit (cdecl)
    call stack with a bytearray: the caller pushes the arguments right-to-left
    (int: 4 bytes, double: 8 bytes, little-endian), and the callee walks over the
    bytes with an integer offset 'ap', exactly like the char *ap in C.
"""
import struct
import sys


def our_printf_v1(fmt: str, *args) -> None:
    ap = iter(args)                      # similar with va_start(ap, fmt);
    print("OurPrintf_V1(): ", end="")
    i = 0
    while i < len(fmt):
        if fmt[i] == '%':  # %: This is the leading sign that denotes the beginning of the format specifier
            i += 1
            if i < len(fmt) and fmt[i] == 'd':
                val = int(next(ap))       # similar with va_arg(ap, int)
                print("%d" % val, end="")
                # flush the buffered data, for debugging
                sys.stdout.flush()
                i += 1
            elif i < len(fmt) and fmt[i] == 'f':
                val = float(next(ap))     # similar with va_arg(ap, double)
                print("%f" % val, end="")
                sys.stdout.flush()
                i += 1
            else:
                # ...
                pass
        else:  # regular character
            print(fmt[i], end="")
            sys.stdout.flush()
            i += 1
    # va_end(ap): nothing to do in Python


def our_printf_v2(fmt: str, *args) -> None:
    """Pass the argument tuple to the '%' operator (like vprintf(fmt, ap))."""
    print("OurPrintf_V2(): ", end="")
    print(fmt % args, end="")


def push_args_32(fmt_addr: int, *args) -> tuple[bytearray, int]:
    """
    Emulate how a caller on a 32-bit x86 system pushes the arguments onto the call stack.

    Returns (stack, offset_of_fmt), where stack is a little-endian bytearray
    (low address at index 0) holding: fmt, then the unnamed arguments.
    int -> 4 bytes, float (C double) -> 8 bytes.
    """
    stack = bytearray(struct.pack("<I", fmt_addr))   # the pointer 'fmt' (4 bytes on 32-bit)
    for a in args:
        if isinstance(a, float):
            stack += struct.pack("<d", a)
        else:
            stack += struct.pack("<i", a)
    return stack, 0


def our_printf32_v3(fmt: str, stack: bytearray, fmt_offset: int) -> None:
    """
    In OurPrintf32_V3(), we do the pointer arithmetic by ourselves on an (emulated) 32-bit system.
    It is not portable.
    But it can help us get a big picture of what is going on under the hood.
    """
    ap = fmt_offset + 4                    # similar with ap = ((char *) &fmt) + sizeof(char *);
    print("OurPrintf_V3(): ", end="")
    # Now ap points to the unnamed parameters.
    i = 0
    while i < len(fmt):
        if fmt[i] == '%':  # %: This is the leading sign that denotes the beginning of the format specifier
            i += 1
            if i < len(fmt) and fmt[i] == 'd':
                ival = struct.unpack_from("<i", stack, ap)[0]   # similar with va_arg(ap, int)
                ap += 4                                         # sizeof(int)
                print("%d" % ival, end="")
                # flush the buffered data, for debugging
                sys.stdout.flush()
                i += 1
            elif i < len(fmt) and fmt[i] == 'f':
                fval = struct.unpack_from("<d", stack, ap)[0]   # similar with va_arg(ap, double)
                ap += 8                                         # sizeof(double)
                print("%f" % fval, end="")
                sys.stdout.flush()
                i += 1
            else:
                # ...
                pass
        else:  # regular character
            print(fmt[i], end="")
            sys.stdout.flush()
            i += 1
    ap = None                              # similar with va_end(ap)
