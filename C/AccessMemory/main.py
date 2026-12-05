"""                How to access memory in C (Python port, emulated with ctypes)

    1.  Types in C

            Primary Types:  
                        char, short, int, long, double, float, ...

            Aggregate Types:  
                        array, struct
                        
            Pointer Types:
                        T *,  where T is a primary/aggregate/pointer type

                        Examples:
                            char *, int *, struct Date *, char **, 


        We don't discuss function pointer in this program.

    2.   Access memory via variable names (for accessing global/local variables)

         For simplicity, we only take global variables as an example in this program.
         But global/local memory areas can be accessed similarly via variable names.
         

    3.   Access memory via pointer variables (for accessing global/local/heap variables)
         
         The object allocated on heap (via malloc()) does not have any name.
         But the pointer variable 'ptr', which points to the heap object, has a name.
         
         void test(void) {
            int *ptr = (int *) malloc(sizeof(int));
            ...
         }

         
         Memory Layout:

                        --------------
         ptr ------>     heap object
                        --------------
                           int

        Again, we only access the global memory area via pointer variables in this program.
        But global/local/heap memory areas can be accessed similarly via pointer variables.

    4.   Low-level pointer arithmetic via MemoryRead64() and MemoryWrite64()

         Low-level pointer arithmetic is essentially integer arithmetic,  
         with the challenge lying in the type of the pointer (T *)    
         and the size of T, determined by sizeof(T). 
                           
    5.  Tested on a 64-bit system (Intel x86_64).


                                                                    COMP9024


    Python port note:
        Python variables are names bound to objects; they have no C type and no stable raw
        address you may write to.  To keep this tutorial meaningful, the C globals below are
        EMULATED with ctypes objects (c_char, c_short, c_int, c_long, c_double, c_int * N,
        a ctypes.Structure and ctypes.POINTER), which own real C-typed memory.
        ctypes.addressof(x) plays the role of &x, and p.contents / p[i] play the role of *p / p[i].
"""

import ctypes  # C-compatible data types: emulates the C globals, pointers, sizeof(), offsetof()

from memory_rw import (memory_read32, memory_read64, memory_write8, memory_write16,
                       memory_write32, memory_write64)

N = 4

"""*************************************************************
    Primary types:
        char, short, int, long, double, float, ...
    Var:
        variable
 *************************************************************"""
cVar = ctypes.c_char(b'A')
sVar = ctypes.c_short(28)
iVar = ctypes.c_int(5)
lVar = ctypes.c_long(2024)
dfVar = ctypes.c_double(3.14)

"""
    Pointer variables which point to primary types

    1. Pointer operator:
        In C, the asterisk operator, *, is used to declare and manipulate pointers.
        (Python: ctypes.POINTER(T) is the type "T *", p.contents or p[0] is "*p")

    2. Address operator:
        &:  the address operator in C.
        (Python: ctypes.pointer(x) is "&x" as a typed pointer, ctypes.addressof(x) is "(long) &x")

Memory Layout:
                    ---------
    pCharVar ---->   'A'
                    ---------
                    char cVar

                    ----------
    pShortVar --->    28
                    ----------
                    short sVar

                    ---------
    pIntVar ----->    5
                    ---------
                    int iVar

                    ---------
    pLongVar ---->    2024
                    ---------
                    long lVar

                    ------------
    pDoubleVar -->    3.14
                    ------------
                    double dfVar
"""
pCharVar = ctypes.pointer(cVar)
pShortVar = ctypes.pointer(sVar)
pIntVar = ctypes.pointer(iVar)
pLongVar = ctypes.pointer(lVar)
pDoubleVar = ctypes.pointer(dfVar)

"""*************************************************************
Aggregate types:
    struct, array
 *************************************************************"""
"""
                    array

    Let us start with one-dimensional arrays.

    N = 4

    Memory Layout:
            --------------------------
             Access Name     Value
            --------------------------
             arr[3]           40
             arr[2]           30
             arr[1]           20
             arr[0]           10
            ------------------------
                  int arr[4]
"""
arr = (ctypes.c_int * N)(10, 20, 30, 40)

"""
                struct

    We assume: sizeof(int) == 4,  sizeof(long) == 8

     ------------------------
     FieldName  FieldOffset
     ------------------------
     day         0
     month       4
     year        8
     ------------------------
       struct Date
"""


class Date(ctypes.Structure):
    _fields_ = [("day", ctypes.c_int),
                ("month", ctypes.c_int),
                ("year", ctypes.c_long)]


date = Date(28, 5, 2024)


def offsetof(struct_type: type, field: str) -> int:
    # C: offsetof(struct Date, day)
    return getattr(struct_type, field).offset


"""*************************************************************
   We assume: sizeof(int) == 4,  sizeof(long) == 8

   Memory Layout:
                    -------------
                      arr[3]
                      arr[2]
                      arr[1]
    pArr -------->    arr[0]
                    -------------
                     int arr[4]


                    --------------------------------
                    FieldName  FieldOffset   Value
                    --------------------------------
   pDate ----->     day         0            28
                    month       4            5
                    year        8            2024
                    --------------------------------
                        struct Date date
 *************************************************************"""
# pointer variables
pArr = ctypes.cast(arr, ctypes.POINTER(ctypes.c_int))  # int *pArr = &arr[0];
pDate = ctypes.pointer(date)                           # struct Date *pDate = &date;


def access_memory_by_variable_names() -> None:
    print("\n\n*************** AccessMemoryByVariableNames() ***************\n\n")
    # access primary types
    print(f"cVar == {cVar.value.decode()} ")
    print(f"sVar == {sVar.value} ")
    print(f"iVar == {iVar.value} ")
    print(f"lVar == {lVar.value} ")
    print(f"dfVar == {dfVar.value:f} \n")

    # access an array
    length = ctypes.sizeof(arr) // ctypes.sizeof(ctypes.c_int)
    for i in range(length):
        print(f"arr[{i}] == {arr[i]}")
        # In C, *(arr+i) is equivalent to arr[i], where arr is an array.
        # arr in "*(arr + i)" is treated as &arr[0]
        print(f"*(arr + {i}) == {ctypes.c_int.from_address(ctypes.addressof(arr) + i * ctypes.sizeof(ctypes.c_int)).value}\n")
    print()

    # access each field of the struct
    print(f"date.day == {date.day} ")
    print(f"date.month == {date.month} ")
    print(f"date.year == {date.year} \n")

    # print(f"pCharVar == {ctypes.addressof(pCharVar.contents):#x}, &cVar == {ctypes.addressof(cVar):#x}")
    # ... (C: #if 0 ... #endif)

    print("\n\n***** Low-level pointer arithmetic in accessing arr[i] and *(arr + i), where arr is an array *******\n\n")
    """
      -----------
        arr[3]
        arr[2]
        arr[1]
        arr[0]
      -----------
       int arr[4]
    """
    addrOfArr = ctypes.addressof(arr)
    # arr[0]
    value = memory_read32(addrOfArr)
    print("MM_INT_64 addrOfArr = (MM_INT_64) &arr[0];")
    print("MM_INT_32 value = MemoryRead32(addrOfArr);")
    print(f"value == arr[0] == {value}")

    #
    print("\n\n***** Low-level pointer arithmetic in accessing date.day, date.month, and date.year *******\n\n")

    addrOfDate = ctypes.addressof(date)
    print("MM_INT_64 addrOfDate = (MM_INT_64)(&date);\n")

    # date.day is at offset 0
    offset = offsetof(Date, "day")
    # addrOfDate + 0
    day = memory_read32(addrOfDate + offset)
    print(f"date.day: MemoryRead32(addrOfDate + {offset}) == {day} ")
    # addrOfDate + 4
    offset = offsetof(Date, "month")
    month = memory_read32(addrOfDate + offset)
    print(f"date.month: MemoryRead32(addrOfDate + {offset}) == {month} ")
    # addrOfDate + 8
    offset = offsetof(Date, "year")
    year = memory_read64(addrOfDate + offset)
    print(f"date.year: MemoryRead64(addrOfDate + {offset}) == {year} ")


def access_memory_by_pointer_variables() -> None:
    print("\n\n*************** AccessMemoryByPointerVariables() ***************\n\n")
    # access primary types
    print(f"cVar == *pCharVar == {pCharVar.contents.value.decode()} ")
    print(f"sVar == *pShortVar == {pShortVar.contents.value} ")
    print(f"iVar == *pIntVar == {pIntVar.contents.value} ")
    print(f"lVar == *pLongVar == {pLongVar.contents.value} ")
    print(f"dfVar == *pDoubleVar == {pDoubleVar.contents.value:f} \n")

    # access an array
    for i in range(N):
        # pArr[i] is equivalent to *(pArr + i), where pArr is a pointer variable.
        print(f"pArr[{i}] == {pArr[i]}")
        # pointer arithmetic: pArr + i moves i * sizeof(int) bytes
        p = ctypes.cast(ctypes.cast(pArr, ctypes.c_void_p).value + i * ctypes.sizeof(ctypes.c_int),
                        ctypes.POINTER(ctypes.c_int))
        print(f"*(pArr + {i}) == {p.contents.value}\n")
    print()

    # access each field of the struct
    print(f"pDate->day == {pDate.contents.day} ")
    print(f"pDate->month == {pDate.contents.month} ")
    print(f"pDate->year == {pDate.contents.year} \n")

    print("\n\n***** Low-level pointer arithmetic in accessing *(pArr + i) and pArr[i], where pArr is a pointer variable *******\n\n")
    """
                    -----------
                      arr[3]
                      arr[2]
                      arr[1]
    pArr -------->    arr[0]
                    -----------
                     int arr[4]
    """
    # &pArr: the address of the memory holding the pointer value
    addrOfpArr = ctypes.addressof(pArr)
    # Read the value of 'pArr', i.e., the address of 'arr'
    addrOfArr = memory_read64(addrOfpArr)
    # arr[0]
    value = memory_read32(addrOfArr)
    print("MM_INT_64 addrOfpArr = (MM_INT_64) (&pArr);")
    print("MM_INT_64 addrOfArr = MemoryRead64(addrOfpArr);")
    print("MM_INT_32 value = MemoryRead32(addrOfArr);")
    print(f"value == arr[0] == {value}")

    print("\n\n***** Low-level pointer arithmetic in accessing pDate->day, pDate->month and pDate->year *******\n\n")
    """
                         --------
            pDate ---->   day
                          month
                          year
                         --------
                     struct Date date;
    """
    addrOfpDate = ctypes.addressof(pDate)
    # Read the value of pDate from memory, i.e., the address of 'struct Date date'
    addrOfDate = memory_read64(addrOfpDate)
    print("MM_INT_64 addrOfpDate = (MM_INT_64) (&pDate);")
    print("MM_INT_64 addrOfDate = MemoryRead64(addrOfpDate);\n")

    # date.day is at offset 0
    offset = offsetof(Date, "day")
    day = memory_read32(addrOfDate + offset)
    print(f"pDate->day: MemoryRead32(addrOfDate + {offset}) == {day} ")
    # addrOfDate + 4
    offset = offsetof(Date, "month")
    month = memory_read32(addrOfDate + offset)
    print(f"pDate->month: MemoryRead32(addrOfDate + {offset}) == {month} ")
    # addrOfDate + 8
    offset = offsetof(Date, "year")
    year = memory_read64(addrOfDate + offset)
    print(f"pDate->year: MemoryRead64(addrOfDate + {offset}) == {year} ")


def test_c_string() -> None:
    print("\n\n*************** TestCString() ***************\n\n")
    """
    In C, strings (character arrays) are terminated by null character '\0' character with value zero.

    https://www.asciitable.com/
    In ASCII, the NUL control code has value 0 (0x00)
    """
    # str is a pointer, which points to the first character of "Hello 9024"  (C: char *str)
    str_ = ctypes.c_char_p(b"Hello 9024")
    # visit each character in "Hello 9024"
    cptr = ctypes.cast(str_, ctypes.c_void_p).value
    while ctypes.c_char.from_address(cptr).value != b"\0":
        print(ctypes.c_char.from_address(cptr).value.decode(), end="")
        cptr += 1
    print()
    print(f"\"{str_.value.decode()}\", sizeof(str) == {ctypes.sizeof(str_)}, strlen(str) == {len(str_.value)} ")

    # character arrays
    charBuf1 = ctypes.create_string_buffer(b"CSE@UNSW")
    charBuf2 = (ctypes.c_char * 9)(b'C', b'S', b'E', b'@', b'U', b'N', b'S', b'W', b'\0')
    print(f"{charBuf1.value.decode()}, sizeof(charBuf1) == {ctypes.sizeof(charBuf1)}, strlen(charBuf1) == {len(charBuf1.value)} ")
    print(f"{charBuf2.value.decode()}, sizeof(charBuf2) == {ctypes.sizeof(charBuf2)}, strlen(charBuf2) == {len(charBuf2.value)}  \n")


def test_memory_write() -> None:
    print("\n\n*************** TestMemoryWrite(): only for explaining low-level pointer arithmetic ***************\n\n")

    addr = ctypes.addressof(cVar)
    memory_write8(addr, ord('B'))
    print(f"cVar = {cVar.value.decode()}")

    addr = ctypes.addressof(sVar)
    memory_write16(addr, 29)
    print(f"sVar = {sVar.value}")

    addr = ctypes.addressof(iVar)
    memory_write32(addr, 6)
    print(f"iVar = {iVar.value}")

    addr = ctypes.addressof(lVar)
    memory_write64(addr, 2025)
    print(f"lVar = {lVar.value}")


def main() -> int:
    print("Hello World")

    access_memory_by_variable_names()
    access_memory_by_pointer_variables()
    test_memory_write()
    test_c_string()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
