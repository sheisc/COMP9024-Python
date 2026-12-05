"""
Python port of src/MemoryLayout.c / src/MemoryLayout.h

    The Memory Layout of a Linux Process (userspace)

     |_____________________|
     |  command line args  |
     |        and          |
     |environment variables|
     |_____________________|
     |                     | Call Stack
     |                     |
     |                     |
     |.....................|
     |                     |
     |                     |
     |                     |
     |                     |
     |                     |  Heap memory area (malloc() and free())
     |                     |
     |                     |
     |                     |
     |_____________________|
     |                     |
     |                     |  Global memory area
     |                     |
     |_____________________|
     |                     |
     |                     |  Code Area
     |_____________________|
     |                     |

A process can be thought of as an instance of a running program.

Its memory space consists of:

Code area
    contains the machine code instructions for the program
    (In CPython: the bytecode of functions lives in code objects.)

Data area

    Global memory area
        contains global/static variables and constant strings.
        In Python, module-level variables play the role of global variables.

    Heap memory area
        dynamically allocated via malloc()/free() in C.
        Python has automatic garbage collection for managing its heap memory
        (CPython mainly uses reference counting).  In this port we use
        ctypes.c_long() to get a real, unnamed, heap-allocated C 'long'.

    Call stack
        dynamically-allocated due to function calls/returns.
        It consists of stack frames (First-In-Last-Out), one for each called function.
        Each frame might contain the return address, local variables, parameters, and temporary variables.

--------------------------------------------------------------------------------------------

EMULATION NOTE:
    Python has no address operator '&' and no pointers.  Where the C program prints
    an address with %p, this port prints a stand-in:
        - ctypes.addressof() of a ctypes object (a real address, but of a heap
          object, not of a slot in the C call stack), or
        - hex(id(obj)) (CPython: the address of the Python object).

                                                    COMP9024
"""
import ctypes

# global variable, visible in all modules that import it
year: int = 2024

# The default value of a global/static variable is 0.
# A leading underscore marks 'number' as private to this module (like 'static' in C).
_number: int = 0

#    "CSE@UNSW" is a constant string.
#    cptr refers to it.
cptr: str = "CSE@UNSW"


# test1() is a global function, visible in all modules that import it
def test1() -> int:
    print("test1()")
    return 2024


# test2() is a "static" function (private by convention: not exported in __all__)
def _test2() -> int:
    # 'count' is a static variable in C (NOT on call stack), but only visible in test2().
    # We emulate it with a function attribute.
    _test2.count += 1
    # How many times test2() has been called
    print("test2() has been called %d times" % _test2.count)
    return 2025


_test2.count = 0


def addr(obj) -> str:
    """Format a stand-in address like C's %p."""
    return hex(id(obj))


def _g() -> None:
    # 'x' is a local variable; a ctypes.c_int gives us something with a real address
    x = ctypes.c_int(30)
    print("g(): x == %d, &x == %s" % (x.value, hex(ctypes.addressof(x))))


# 'fptr' is a function parameter (functions are first-class objects in Python)
def _test_polymorphism(fptr) -> None:
    print("\nInside TestPolymorphism(): ")
    #  fptr() is an indirect function call.
    #
    #  Polymorphism:
    #     The identical code 'fptr()' exhibits varying behaviors.
    #     (1) when TestPolymorphism(test1) is invoked, 'fptr()' will call test1()
    #     (2) when TestPolymorphism(test2) is invoked, 'fptr()' will call test2()
    val = fptr()
    # &fptr: stand-in is the id() of a box holding the parameter
    fptr_box = [fptr]
    print("fptr() == %d, fptr == %s, &fptr == %s" % (val, addr(fptr), addr(fptr_box)))
    # g() is a direct function call
    _g()


def test_memory_layout() -> None:
    #                 --------
    #     pLong ---->   2024
    #                 --------
    #                 heap-allocated variable (unnamed)
    p_long = ctypes.pointer(ctypes.c_long())   # like malloc(sizeof(long))
    p_long.contents.value = 2024
    print("\n\n*pLong == %d, pLong == %s, &pLong == %s\n" %
          (p_long.contents.value, hex(ctypes.addressof(p_long.contents)), hex(ctypes.addressof(p_long))))

    # In Python, a function name is a reference to the function object (like &test1 in C)
    _test_polymorphism(test1)
    _test_polymorphism(_test2)
    # free(pLong): the garbage collector releases it when no longer referenced
    del p_long
