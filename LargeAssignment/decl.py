"""
Declaration (port of src/decl.h and src/decl.c)

        long id;
"""
from __future__ import annotations

import lex
from emit import EmitAssembly, EmitComments
from expr import (CPU_WORD_SIZE_IN_BYTES, AstExprNodePtr, CreateAstExprNode, Expect,
                  GetNodeNameInAssembly, GetNodeNameInIR)
from lex import TK_ID, TK_INT


def Declaration() -> AstExprNodePtr:
    """
    Declaration:
      long id;

    To declare a global variable or a local variable.
    """
    dec = None
    Expect(TK_INT)
    if lex.curToken.kind == TK_ID:
        # FIXME: the default type is integer
        dec = CreateAstExprNode(TK_ID, lex.curToken.value, None, None)
        lex.NEXT_TOKEN()
    else:
        Expect(TK_ID)
    return dec


SYMBOL_TABLE_OUTPUT_FMT = "# %12s        %s"


def OutputGlobalVarInfo(globalVar: AstExprNodePtr) -> None:
    EmitComments("\n")
    EmitComments("# ----------------------------")
    EmitComments(SYMBOL_TABLE_OUTPUT_FMT, "AccessName", "Global Var")
    EmitComments("# ----------------------------")

    EmitComments(SYMBOL_TABLE_OUTPUT_FMT, GetNodeNameInAssembly(globalVar),
                 GetNodeNameInIR(globalVar))
    EmitComments("# ----------------------------")
    EmitComments("\n")


def EmitGlobalDeclarationNode(pNode: AstExprNodePtr) -> None:
    """
    Generate assembly code for a global variable (only supporting long integers).


    Put it in the data section (global area) in the assembly file.

    Example:
        long year;

    Assembly:

    .data
      .comm    year, 8

    ------------------------------------------------------------------------------

    .comm
            Declares a common memory area for data that is not initialized.
            For a global variable.
    .lcomm
            Declares a local common memory area for data that is not initialized.
            For a static variable.
    Syntax

    .comm symbol, length
    """
    if pNode and pNode.op == TK_ID:
        OutputGlobalVarInfo(pNode)
        EmitAssembly(".comm	%s, %d", GetNodeNameInAssembly(pNode), CPU_WORD_SIZE_IN_BYTES)
