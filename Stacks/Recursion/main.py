"""
                Recursive functions and call stack

    1.  Observe the stack frames when calling a recursive function

    2.  Different versions/instances of the local variable 'n' in Factorial(n)

    3.  The Memory Layout of a Linux Process (userspace)

    Python port: Python has no '&' operator.  Each call of factorial() creates a
    new Python frame with its own local 'n'; to show that the instances are
    different, we store n in a ctypes.c_long and print ctypes.addressof() as a
    stand-in for &n.  The addresses are NOT on the native call stack and will not
    necessarily decrease like in C.

                                                                    COMP9024
"""
import ctypes

from memory_layout import test_memory_layout


def factorial(n: int) -> int:
    n_box = ctypes.c_long(n)   # stand-in for the stack slot of the parameter 'n'
    print("Factorial(): n = %d, &n = %s" % (n_box.value, hex(ctypes.addressof(n_box))))
    if n <= 1:
        # the base case for the recursive function
        return 1
    else:
        result = factorial(n - 1)
        result = result * n
        return result


def main() -> None:
    n = 4
    n_box = ctypes.c_long(n)
    print("main(): n = %d, &n = %s" % (n_box.value, hex(ctypes.addressof(n_box))))

    x = factorial(n)

    print("\nFactorial(%d) = %d" % (n, x))

    test_memory_layout()


if __name__ == "__main__":
    main()
