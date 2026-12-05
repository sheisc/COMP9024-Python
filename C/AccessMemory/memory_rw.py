"""
    Memory Read/Write: for explaining low-level pointer arithmetic (port of src/MemoryRW.c)

    Python cannot dereference an integer address directly.  We use ctypes:
        ctypes.c_int32.from_address(address).value
    which views the raw bytes at @address as a C int32, i.e. the same as
        *((int *) address)
    in C.  WARNING: like in C, a wrong address crashes the interpreter.
"""
import ctypes

# assume sizeof(long) == 8, ...
# Like C's typedef, we give a type (e.g., ctypes.c_int8 for char) a new name (e.g., MM_INT_8).
MM_INT_8 = ctypes.c_int8
MM_INT_16 = ctypes.c_int16
MM_INT_32 = ctypes.c_int32
MM_INT_64 = ctypes.c_int64


# read one byte (8 bits) from the memory block at the specified address
def memory_read8(address: int) -> int:
    cptr = MM_INT_8.from_address(address)
    return cptr.value


# read two bytes (16 bits) from the memory block at the specified address
def memory_read16(address: int) -> int:
    sptr = MM_INT_16.from_address(address)
    return sptr.value


# read four bytes (32 bits) from the memory block at the specified address
def memory_read32(address: int) -> int:
    iptr = MM_INT_32.from_address(address)
    return iptr.value


# read eight bytes (64 bits) from the memory block at the specified address
def memory_read64(address: int) -> int:
    lptr = MM_INT_64.from_address(address)
    return lptr.value


# write the 8-bit data to the memory block at the specified address
def memory_write8(address: int, val: int) -> None:
    cptr = MM_INT_8.from_address(address)
    cptr.value = val


# write the 16-bit data to the memory block at the specified address
def memory_write16(address: int, val: int) -> None:
    sptr = MM_INT_16.from_address(address)
    sptr.value = val


# write the 32-bit data to the memory block at the specified address
def memory_write32(address: int, val: int) -> None:
    iptr = MM_INT_32.from_address(address)
    iptr.value = val


# write the 64-bit data to the memory block at the specified address
def memory_write64(address: int, val: int) -> None:
    lptr = MM_INT_64.from_address(address)
    lptr.value = val
