"""
 Include Guard (C) vs. Python modules

   In C, a header guard (#ifndef MYADD_H ... #endif) is used to avoid the problem of
   double inclusion: main.c includes "myadd.h" directly and again via "main.h".
   Without the guard, gcc reports "redefinition of 'struct BiTree'".

   Python does not need include guards: a module is executed only once and then cached
   in sys.modules, so `import myadd` in several modules is harmless.

   Also see the header guard in the following header file (Python.h)
   https://github.com/python/cpython/blob/main/Include/Python.h
"""
from __future__ import annotations

from dataclasses import dataclass


def add(a: int, b: int) -> int:
    return a + b


# definitions of a type can be put in a module (C: in the header file)
@dataclass
class BiTree:
    left: BiTree | None
    right: BiTree | None
    val: int


PUT_DEFINITIONS_HERE = False

#  In C: don't put definitions of global variables and functions in a header file.
#  Put these definitions in a *.c file; their declarations can be put in a header file.
#
#  extern int term;      // declaration of a global variable
#  int GetYear(void);    // declaration of a global function
#
#  In Python there is no declaration/definition split: a module defines its names.
if PUT_DEFINITIONS_HERE:
    term = 2

    # In C, 'int GetYear1()' accepts any number of arguments while 'int GetYear2(void)'
    # accepts none.  In Python, a function with no parameters accepts no arguments.
    def get_year() -> int:
        return 2024
