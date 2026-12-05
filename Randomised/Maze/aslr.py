"""
Python port of ASLR.c

    Address Space Layout Randomization (ASLR): run it several times and the
    printed address changes.

    Python has no '&' operator.  We put 'year' in a ctypes.c_int and print
    ctypes.addressof() (the address of the C int inside the Python object,
    which lives in the heap, not on the native call stack).  The address
    still changes from run to run because of ASLR.
"""
import ctypes


def main() -> None:
    year = ctypes.c_int(2024)
    print("&year == %s " % hex(ctypes.addressof(year)))


if __name__ == "__main__":
    main()
