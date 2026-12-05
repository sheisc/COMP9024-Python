"""Function definitions in scc (port of src/func.h and src/func.c)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import error
import lex
import stmt
from emit import EmitAssembly, EmitComments, EmitEpilogue, EmitLabel, EmitPrologue
from expr import (CPU_WORD_SIZE_IN_BYTES, MAX_PARAMETER_CNT, NUM_OF_ARGS_IN_REGS,
                  AstExprNode, Expect, GetFrameSize, GetNodeNameInAssembly,
                  GetNodeNameInIR, GetTmpVarNum, ResetFrameSize)
from lex import TK_COMMA, TK_FUNC, TK_ID, TK_LPAREN, TK_RPAREN, Token, Value

MAX_PARAMETERS_CNT = 10
MAX_LOCAL_VARS_CNT = 64


@dataclass
class AstFuncDefNode:
    """Abstract syntax tree node for a function definition."""
    # TK_FUNC
    op: int = 0
    # Function's name
    value: Value = field(default_factory=Value)

    ###############################################
    # The local symbol table of the function:
    #
    #     paras and local_vars
    #
    ###############################################

    # for function parameters
    paras: list[AstExprNode] = field(default_factory=list)
    # number of parameters defined
    para_cnt: int = 0
    # for local variables
    local_vars: list[AstExprNode] = field(default_factory=list)
    # number of local variables defined in the function body
    local_vars_cnt: int = 0

    # number of temporary variables
    tmpVarNum: int = 0
    # the frame size (including stack space needed for local and temporary variables)
    frameSize: int = 0

    # funcBody
    funcBody: Optional["stmt.AstStmtNode"] = None
    # next function
    next: Optional["AstFuncDefNode"] = None


AstFuncDefNodePtr = Optional[AstFuncDefNode]

#  https://en.wikipedia.org/wiki/X86_calling_conventions
#  See "System V AMD64 ABI"
#
#  funcName (parameter1, parameter2, parameter3, parameter4, parameter5, parameter6,
#            parameter7, parameter8, ...) {
#
#  }
#
#  --------------------------------------------------------------------
#
#           The Stack Layout in SCC When A Function Is Called
#
# The offset of the 7th parameter, counting from 1
#
#  ....
#  parameter 8       --------  offset 24,  pushed by caller                 24(%rbp)
#  parameter 7       --------  offset 16,  pushed by caller                 16(%rbp)
#  return address    --------  offset 8                                     8 (%rbp)
#  caller's rbp      --------  offset 0    <-------------------------------------------  callee's rbp
#  parameter 1       --------  offset -8,        for rdi, saved by SCC,     -8(%rbp)
#  parameter 2       --------  offset -16,       for rsi, saved by SCC,     -16(%rbp)
#  parameter 3       --------  offset -24,       for rdx, saved by SCC,     -24(%rbp)
#  parameter 4       --------  offset -32,       for rcx, saved by SCC,     -32(%rbp)
#  parameter 5       --------  offset -40,       for r8,  saved by SCC,     -40(%rbp)
#  parameter 6       --------  offset -48,       for r9,  saved by SCC,     -48(%rbp)
#  ....
#  local variables/temps
OFFSET_OF_PARAMETER_7 = 16

curFuncDef: AstFuncDefNodePtr = None


def _Error(fmt: str, *args) -> None:
    file, line = error.src_loc()
    error.Error(file, line, fmt, *args)


def CreateFuncDefNode(funcId: Token) -> AstFuncDefNode:
    """Create an AST node for one function definition."""
    return AstFuncDefNode(op=TK_FUNC, value=funcId.value.copy())


def sanity_check(func: AstFuncDefNode) -> None:
    # FIXME
    # check whether there are redefinitions of local variables and parameters.
    pass


def FunctionDefinition() -> AstFuncDefNode:
    """
    FunctionDefinition:
      id(id, id, id, ..., id) {

      }
    """
    assert lex.curToken.kind == TK_ID
    # curToken contains the function's name.
    func = CreateFuncDefNode(lex.curToken)
    lex.NEXT_TOKEN()
    Expect(TK_LPAREN)
    para_cnt = 0
    ResetFrameSize()
    # This loop handles the parameters.
    while lex.curToken.kind == TK_ID:
        para = AstExprNode(op=TK_ID, value=lex.curToken.value.copy())
        # https://en.wikipedia.org/wiki/X86_calling_conventions
        #
        #  See "System V AMD64 ABI"
        #
        #  Also have a look at the comments for OFFSET_OF_PARAMETER_7 in func.py.
        #  To keep it simple, we save this information in the AST.
        if para_cnt < NUM_OF_ARGS_IN_REGS:
            para.offset = -((para_cnt + 1) * CPU_WORD_SIZE_IN_BYTES)
        else:
            para.offset = (OFFSET_OF_PARAMETER_7
                           + (para_cnt - NUM_OF_ARGS_IN_REGS) * CPU_WORD_SIZE_IN_BYTES)
        func.paras.append(para)
        para_cnt += 1
        if para_cnt > MAX_PARAMETER_CNT:
            _Error("only %d parameters allowed", MAX_PARAMETER_CNT)
        lex.NEXT_TOKEN()
        if lex.curToken.kind == TK_COMMA:
            lex.NEXT_TOKEN()
            if lex.curToken.kind != TK_ID:
                _Error("',' redundant")
        elif lex.curToken.kind == TK_RPAREN:
            break
        else:
            _Error("',' or ')' expected")
    Expect(TK_RPAREN)
    func.para_cnt = para_cnt
    # To be used by calling GetCurFuncDef()
    SetCurFuncDef(func)
    # Parse the function body
    func.funcBody = stmt.CompoundStatement()
    # To be simple,
    # after parsing a function definition, we also get its frame size in scc.
    func.frameSize = GetFrameSize()
    func.tmpVarNum = GetTmpVarNum()
    sanity_check(func)
    return func


def FunctionDefinitions() -> AstFuncDefNodePtr:
    """
    FunctionDefinitions:
      FunctionDefinition  FunctionDefinition ...  FunctionDefinition

    One FunctionDefintion is as follows:

      id(id, id, id, ..., id) {

      }
    """
    # Create a linked list of function definitions
    first: AstFuncDefNodePtr = None
    pre: AstFuncDefNodePtr = None
    # traverse each function defintion
    while lex.curToken.kind == TK_ID:
        cur = FunctionDefinition()
        if pre is None:
            first = cur
        else:
            pre.next = cur
        pre = cur
    return first


def GetCurFuncDef() -> AstFuncDefNodePtr:
    """Get the AST node of the current function we are parsing"""
    return curFuncDef


def SetCurFuncDef(func: AstFuncDefNodePtr) -> None:
    """Save the AST node of the current function into a module-level variable."""
    global curFuncDef
    curFuncDef = func


SYMBOL_TABLE_OUTPUT_FMT = "# %12s        %s"


def OutputFrameInfo(func: AstFuncDefNode) -> None:
    EmitComments("\n")
    EmitComments("# Table of Function Parameters")
    EmitComments("# ----------------------------")
    EmitComments(SYMBOL_TABLE_OUTPUT_FMT, "AccessName", "Name")
    EmitComments("# ----------------------------")
    for i in range(func.para_cnt):
        EmitComments(SYMBOL_TABLE_OUTPUT_FMT, GetNodeNameInAssembly(func.paras[i]),
                     GetNodeNameInIR(func.paras[i]))
    EmitComments("# ----------------------------")
    EmitComments("\n")

    EmitComments("# Table of Local Variables")
    EmitComments("# ----------------------------")
    EmitComments(SYMBOL_TABLE_OUTPUT_FMT, "AccessName", "Name")
    EmitComments("# ----------------------------")
    EmitComments("#")
    for i in range(func.local_vars_cnt):
        EmitComments(SYMBOL_TABLE_OUTPUT_FMT, GetNodeNameInAssembly(func.local_vars[i]),
                     GetNodeNameInIR(func.local_vars[i]))
    EmitComments("# ----------------------------")
    EmitComments("\n")


# The six physical registers specified in "System V AMD64 ABI"
#
#     https://en.wikipedia.org/wiki/X86_calling_conventions
x64ArgRegs = ["rdi", "rsi", "rdx", "rcx", "r8", "r9"]


def EmitFuncDefNode(func: AstFuncDefNodePtr) -> None:
    """Generate x86_64 assembly code for a function definition."""
    while func:
        SetCurFuncDef(func)
        # The following 'paraNames' is used to save the parameter names in a function defintion.
        #
        # e.g.,
        #  "argc,argv,env" in main(argc,argv,env)
        paraNames = ",".join(GetNodeNameInIR(func.paras[i]) for i in range(func.para_cnt))
        EmitComments("\n\n\n\n\n# *****************************  %s(%s)  "
                     "*****************************",
                     func.value.name, paraNames)
        EmitComments("# Code Section")

        # .text
        # .globl	funcName
        # funcName:
        EmitLabel(".text")
        EmitLabel(".globl %s", func.value.name)
        EmitLabel("%s:", func.value.name)
        EmitPrologue(func)
        OutputFrameInfo(func)
        # Simple policy:
        #    Save the contents of the six register onto the call stack.
        #    Take a look at the comments for OFFSET_OF_PARAMETER_7 in func.py
        #
        #    It is a simple policy, but not performant.
        #    We have to reload these arguments from stack when they are needed (not performant).
        EmitComments("# Simple policy for saving arguments passed in registers")
        i = 0
        while i < func.para_cnt and i < NUM_OF_ARGS_IN_REGS:
            EmitAssembly("movq %%%s, %d(%%rbp)", x64ArgRegs[i], -(i + 1) * CPU_WORD_SIZE_IN_BYTES)
            i += 1
        EmitComments("\n")
        stmt.EmitStatementNode(func.funcBody)
        EmitEpilogue()
        func = func.next
