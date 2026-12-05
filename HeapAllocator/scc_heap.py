"""
***************************************************************************************
                A customized heap allocator.

  (1) Based on a free memory-block list (i.e., a singly linked list)

  (2) Some low-level pointer arithmetic involved.

  (3) def our_malloc(size: int) -> int

  (4) def our_free(addr: int) -> None

  (5) Please complete the code in Q1-Q10 in this file.

  (6) Refer to the comments in main.py (TestSccHeap.c in the C version) for an overview.

                                                                COMP9024
***************************************************************************************

Python port of src/SccHeap.c and src/SccHeap.h.

                        What is emulated (Python has no raw pointers)
                        ---------------------------------------------

  * The C array 'static char heap[HEAP_SIZE]' is emulated by a bytearray of HEAP_SIZE bytes.

  * Pointers are plain Python ints holding (emulated) memory addresses.
    The heap starts at the address HEAP_BASE (the address of the bytearray's buffer, obtained
    via ctypes, plays the role of &heap[0]); NULL is 0.

  * heap_size_t (unsigned long) and pointers are 8 bytes, little-endian, like on x86-64 Linux.
    load_heap_size_t()/store_heap_size_t() read/write 8 bytes in the heap,
    which is what '*ptr' and 'ptr->field' do in C.

  * A struct HeapMemBlock at address p is laid out as in C:
        p + 0:  heap_size_t size
        p + 8:  struct HeapMemBlock *next

  * Accessing an address outside the emulated heap (e.g., dereferencing NULL) raises
    SegmentationFault, which emulates the 'Segmentation fault' of the C program.
"""
import ctypes
import struct

# C: typedef unsigned long heap_size_t;
SIZEOF_HEAP_SIZE_T = 8
# sizeof(void *) on a 64-bit machine
SIZEOF_POINTER = 8

NULL = 0

HEAP_SIZE = 4 * 1024

RESIDUE = 8

# see the comments for STACK_SIZE_ALIGNED() in src/emit.c
ALIGN = 3


def ROUND(s: int) -> int:
    return (((1 << ALIGN) - 1) + s) & (~((1 << ALIGN) - 1))


# use it as heap space via our_malloc() and our_free()
heap = bytearray(HEAP_SIZE)
# the (emulated) address of heap[0]
HEAP_BASE = ctypes.addressof((ctypes.c_char * HEAP_SIZE).from_buffer(heap))

# whether the heap allocator has been initialized
init = 0


class SegmentationFault(Exception):
    """Raised when the program accesses memory outside the emulated heap."""


def _offset(addr: int, nbytes: int) -> int:
    off = addr - HEAP_BASE
    if off < 0 or off + nbytes > HEAP_SIZE:
        raise SegmentationFault(f"invalid memory access at address {hex(addr)}")
    return off


def load_heap_size_t(addr: int) -> int:
    """C: *(heap_size_t *) addr"""
    return struct.unpack_from("<Q", heap, _offset(addr, SIZEOF_HEAP_SIZE_T))[0]


def store_heap_size_t(addr: int, val: int) -> None:
    """C: *(heap_size_t *) addr = val"""
    struct.pack_into("<Q", heap, _offset(addr, SIZEOF_HEAP_SIZE_T), val & 0xFFFFFFFFFFFFFFFF)


# Represents a free memory block in the linked list.
#
#   struct HeapMemBlock {
#       // The size of the memory block managed, including the 'next' field, but excluding the 'size' field.
#       heap_size_t size;
#       // Pointing to its successor
#       struct HeapMemBlock *next;
#   };
#
# The following accessors emulate 'p->size' and 'p->next', where p is the address of a HeapMemBlock.
OFFSET_OF_SIZE = 0
OFFSET_OF_NEXT = SIZEOF_HEAP_SIZE_T


def get_size(p: int) -> int:
    return load_heap_size_t(p + OFFSET_OF_SIZE)


def set_size(p: int, val: int) -> None:
    store_heap_size_t(p + OFFSET_OF_SIZE, val)


def get_next(p: int) -> int:
    return load_heap_size_t(p + OFFSET_OF_NEXT)


def set_next(p: int, val: int) -> None:
    store_heap_size_t(p + OFFSET_OF_NEXT, val)


# struct HeapMemBlock *first;
first = NULL


def initial_heap() -> None:
    """Initialize the heap allocator"""
    global first
    first = HEAP_BASE
    # excluding the memory occupied by the 'size' field
    set_size(first, HEAP_SIZE - SIZEOF_HEAP_SIZE_T)
    set_next(first, NULL)


def our_malloc(size: int) -> int:
    """
    1. The our_malloc() function allocates @size bytes and returns a pointer to the allocated memory.

    2. The memory allocated is not initialized.
    """
    global init, first
    if not init:
        init = 1
        initial_heap()
    if size <= 0:
        return NULL
    #
    aligned_size = ROUND(size)

    cur = NULL
    pre = NULL
    # heap_size_t *ptr = NULL;
    ptr = NULL

    cur = first
    while cur != NULL:
        if get_size(cur) >= aligned_size:
            if get_size(cur) >= (aligned_size + RESIDUE + SIZEOF_HEAP_SIZE_T):
                """
                When the memory block is large enough after cutting,
                    just cut (aligned_size + sizeof(heap_size_t)) bytes of memory from the end of the block.

                    (1) aligned_size bytes of memory will be returned and used as heap memory.

                    (2) sizeof(heap_size_t) bytes of memory will be used to
                        save the size of memory returned (i.e., aligned_size).

                        In this way, when the allocated memory is returned via our_free(addr),
                        our heap allocator can know its size (i.e., aligned_size).

                        Please refer to:

                            def our_free(addr: int) -> None

                Q1. Reset cur->size to be (cur->size - aligned_size - sizeof(heap_size_t)).
                    i.e., set_size(cur, ...)
                Q2. Let ptr be (cur + cur->size + sizeof(heap_size_t)),
                    i.e., skipping the HeapMemBlock managed by cur.
                Q3. Save the value of aligned_size into the memory location pointed to by ptr.
                    i.e., store_heap_size_t(ptr, ...)
                """

                ####################################################################################
                #
                #    Please read the above comments first and then complete the following code.
                #
                ####################################################################################

                # Q1. ___________________
                # Q2. ___________________
                # Q3. ___________________

                # C: return (ptr + 1);   where ptr is a 'heap_size_t *'
                return ptr + SIZEOF_HEAP_SIZE_T
            else:
                """
                When the memory block is not large, no cutting is performed any more.
                Just remove cur from the linked list.

                If pre is NULL (i.e., cur is the first node in the list),
                    reset first (i.e., the original second node now becomes the first node)
                else
                    let cur's successor be pre's successor.
                """
                if pre == NULL:
                    first = get_next(first)
                else:
                    set_next(pre, get_next(cur))
                return cur + SIZEOF_HEAP_SIZE_T
        pre = cur
        cur = get_next(cur)
    return NULL


def merge_if_adjacent(one: int, two: int) -> None:
    """
    If the two nodes are adjacent,
      merge them into one node.
    """
    if one > two:
        one, two = two, one
    if one + get_size(one) + SIZEOF_HEAP_SIZE_T == two:
        """
        When @two is merged into @one,
        sizeof(heap_size_t) bytes of memory space occupied by its field 'size'
        can be released and used as heap space.

        So, we have
            one->size += two->size + sizeof(heap_size_t);
        """
        set_size(one, get_size(one) + get_size(two) + SIZEOF_HEAP_SIZE_T)
        set_next(one, get_next(two))


def our_free(addr: int) -> None:
    """
    The our_free() function frees the memory space pointed to by @addr,
    which must have been returned by a previous call to our_malloc().

    If addr is NULL, no operation is performed.
    """
    global first
    if addr == NULL:
        return

    # heap_size_t *ptr = (heap_size_t *) addr;
    ptr = addr
    # Let freed_node point to the memory block, i.e., (struct HeapMemBlock *)(ptr - 1)
    freed_node = ptr - SIZEOF_HEAP_SIZE_T
    # Initialize its next field to be NULL.
    set_next(freed_node, NULL)
    """
                WARNING

        The field freed_node->size has already been set to 'aligned_size' in our_malloc().
        and it will be used in merge_if_adjacent().
    """

    # If the free memory block list is empty, then just need to insert the node
    if first == NULL:
        first = freed_node
        return

    pre = NULL
    cur = NULL
    """
    1. When the control flow gets here, we are sure that 'first' is not NULL

    2. The linked list is sorted by ascending memory block addresses (from low to high).

    3. The following loop tries to insert the freed_node into the linked list.
    """
    assert first != NULL
    cur = first
    while cur != NULL:
        if cur > freed_node:  # The insert point found
            if pre == NULL:
                """
                When pre is NULL (no predecessor node),
                    cur is the first node in the list.

                Q4. Let the freed_node be the new first node.
                Q5. Let cur be the successor of freed_node
                Q6. Merge freed_node and cur if they are adjacent
                """
                ####################################################################################
                #
                #    Please read the above comments first and then complete the following code (Q4-Q6).
                #
                ####################################################################################

                # Q4. ___________________
                # Q5. ___________________
                # Q6. ___________________
                pass
            else:
                """
                When pre is not NULL,
                    cur is not the first node in the list.

                Let us insert freed_node into the position between pre and cur.

                Q7. Let freed_node be the successor of pre
                Q8. Let cur be the successor of freed_node
                Q9. Merge freed_node and cur if they are adjacent
                Q10. Merge pre and freed_node if they are adjacent
                """
                ####################################################################################
                #
                #    Please read the above comments first and then complete the following code (Q7-Q10).
                #
                ####################################################################################

                # Q7. ___________________
                # Q8. ___________________
                # Q9. ___________________
                # Q10. __________________
                pass
            return
        pre = cur
        cur = get_next(cur)
    """
        1. When the control flow reaches here, it means that
        no insert point has been found in the above loop.

        2. It also means the freed_node should be inserted at the end of the linked list.
        (i.e., its memory address is larger than that of any node in the list).

        3. The variable 'pre' must point to the last node of the linked list
        after the above loop.
    """
    assert pre != NULL
    set_next(pre, freed_node)
    merge_if_adjacent(pre, freed_node)


def print_list() -> None:
    """
    For testing.
    """
    global init
    if not init:
        init = 1
        initial_heap()
    cur = first
    while cur != NULL:
        print(f"[{hex(cur)},{get_size(cur)}]", end="")
        if get_next(cur):
            print("-->", end="")
        else:
            print()
        cur = get_next(cur)


# if USE_OUR_MALLOC_FREE is True
#     Use our_malloc() and our_free()
# else
#     (the C version uses malloc() and free() in the C library; not available in this port)
USE_OUR_MALLOC_FREE = True


def scc_malloc(size: int) -> int:
    assert USE_OUR_MALLOC_FREE
    return our_malloc(size)


def scc_free(addr: int) -> None:
    assert USE_OUR_MALLOC_FREE
    our_free(addr)
