"""
Python port of src/TestSccHeap.c

1. After completing the code in Q1-Q10 in scc_heap.py, we can run the following commands.

    HeapAllocator$ python3 main.py


2. If everything goes well, we will see the output as follows.
   The addresses might differ (in this Python port, the emulated heap lives in a bytearray).

[0x55797dcdc040,4088]

************** SccMalloc() *****************

void * ptr16 = SccMalloc(16)

	[0x55797dcdc040,4064]

void * ptr32 = SccMalloc(32)

	[0x55797dcdc040,4024]

void * ptr48 = SccMalloc(48)

	[0x55797dcdc040,3968]

void * ptr64 = SccMalloc(64)

	[0x55797dcdc040,3896]

void * ptr80 = SccMalloc(80)

	[0x55797dcdc040,3808]

************** SccFree() *****************

SccFree(ptr32)

	[0x55797dcdc040,3808]-->[0x55797dcdd000,32]

SccFree(ptr64)

	[0x55797dcdc040,3808]-->[0x55797dcdcf80,64]-->[0x55797dcdd000,32]

SccFree(ptr16)

	[0x55797dcdc040,3808]-->[0x55797dcdcf80,64]-->[0x55797dcdd000,56]

SccFree(ptr48)

	[0x55797dcdc040,3808]-->[0x55797dcdcf80,184]

SccFree(ptr80)

	[0x55797dcdc040,4088]
"""
import sys

from scc_heap import SegmentationFault, print_list, scc_free, scc_malloc

# C: the variables ptr16, ptr32, ... created by the macro ALLOC(n) via token pasting (ptr##n)
ptrs: dict[int, int] = {}


def ALLOC(n: int) -> None:
    """
    The C version uses a macro with the '##' preprocessing operator (token pasting):

        #define ALLOC(n)                                                    \\
            printf("\\nvoid * ptr%d = SccMalloc(%d)\\n\\n\\t", (n), (n));       \\
            void *ptr##n = SccMalloc(n);                                    \\
            printList();

    In Python, we keep the pointers in a dictionary instead: ptrs[n] plays the role of ptr##n.
    """
    print(f"\nvoid * ptr{n} = SccMalloc({n})\n\n\t", end="")
    ptrs[n] = scc_malloc(n)
    print_list()


def FREE(n: int) -> None:
    print(f"\nSccFree(ptr{n})\n\n\t", end="")
    scc_free(ptrs[n])
    print_list()


def main() -> None:
    print_list()

    print("\n************** SccMalloc() *****************")
    ALLOC(16)
    ALLOC(32)
    ALLOC(48)
    ALLOC(64)
    ALLOC(80)

    print("\n************** SccFree() *****************")

    FREE(32)
    FREE(64)
    FREE(16)
    FREE(48)
    FREE(80)


if __name__ == "__main__":
    try:
        main()
    except SegmentationFault as e:
        # Emulate a crash of the C program (e.g., before Q1-Q10 are completed)
        sys.stdout.flush()
        print(f"Segmentation fault ({e})", file=sys.stderr)
        sys.exit(139)
