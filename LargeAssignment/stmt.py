"""Statements in scc: if, while, do-while, output(id), input(id), return, ...
(port of src/stmt.h and src/stmt.c)"""
from __future__ import annotations

import os
import signal
import sys
from dataclasses import dataclass, field
from typing import Optional

import error
import func as funcmod
import lex
from decl import Declaration, EmitGlobalDeclarationNode
from emit import (INPUT_FORMAT_STR_NAME, OUTPUT_FORMAT_STR_NAME, EmitAssembly,
                  EmitComments, EmitIR, EmitLabel)
from expr import (AstExprNode, AllocFrameOffset, CreateAstExprNode, EmitAstExprNode,
                  Expect, Expression, FunctionCallExpression, GetNodeNameInAssembly,
                  GetNodeNameInIR)
from lex import (MAX_ID_LEN, TK_ASSIGN, TK_CALL, TK_COMPOUND, TK_DO, TK_ELSE,
                 TK_GLOBAL_DECL_STMT, TK_GLOBAL_DECL_STMTS, TK_ID, TK_IF, TK_INPUT,
                 TK_INT, TK_LABEL, TK_LBRACE, TK_LOCAL_DECL_STMT, TK_LPAREN, TK_OUTPUT,
                 TK_RBRACE, TK_RETURN, TK_RPAREN, TK_SEMICOLON, TK_WHILE, Value)


@dataclass
class AstStmtNode:
    """
    AST node for different statements.
    We use the field op to distinguish different statements.
    """
    # The kind of a statement.
    # To keep it simple, we reuse the token kinds defined in lex.py.
    op: int = 0
    # The value got from lex.py
    #      name of id,  integer values, ...
    value: Value = field(default_factory=Value)
    # 1. Used in IfStatement and WhileStatement for labels
    #     See the comments for IfStatement() in stmt.py.
    # 2. Other statements might use these fields for other purposes.
    #     see ExpressionStatement()
    kids: list[Optional[AstExprNode]] = field(default_factory=lambda: [None, None])
    # 1. See IfStatement() in stmt.py
    #       if (expr)
    #         thenStmt
    #       else
    #         elseStmt
    #
    #       nextStmt
    #  2. Other statements might reuse part of these fields.
    #     For example, WhileStatement only use expr, thenStmt, and next.
    expr: Optional[AstExprNode] = None
    thenStmt: Optional["AstStmtNode"] = None
    elseStmt: Optional["AstStmtNode"] = None
    next: Optional["AstStmtNode"] = None


AstStmtNodePtr = Optional[AstStmtNode]


def IS_PREFIX_OF_DECL(tk: int) -> bool:
    return tk == TK_INT


# The first token of a statement
prefixOfStmt = [TK_ID, TK_IF, TK_WHILE,
                TK_LBRACE, TK_INT, TK_INPUT,
                TK_OUTPUT, TK_RETURN, TK_DO]

labelNo: int = 0


def _Error(fmt: str, *args) -> None:
    file, line = error.src_loc()
    error.Error(file, line, fmt, *args)


def NewLabel() -> int:
    global labelNo
    labelNo += 1
    return labelNo - 1


def CreateLabelNode() -> AstExprNode:
    value = Value(name=("Label_%d" % NewLabel())[:MAX_ID_LEN - 1])
    return CreateAstExprNode(TK_LABEL, value, None, None)


def CreateStmtNode(op: int) -> AstStmtNode:
    return AstStmtNode(op=op)


def isPrefixOfStatement(tk: int) -> bool:
    """Test whether the token tk can be the first token of a statement in scc."""
    return tk in prefixOfStmt


def _AppendStmt(last: AstStmtNodePtr, stmt: AstStmtNodePtr) -> AstStmtNode:
    """
    C: *pStmt = Statement(); pStmt = &((*pStmt)->next);

    Append @stmt after @last and return the new last node.
    When @last is NULL (e.g., the unfinished DoWhileStatement() returned NULL),
    the C version dereferences a NULL pointer and crashes with a segmentation fault.
    We emulate that crash here.
    """
    if last is None:
        sys.stdout.flush()
        sys.stderr.write("scc: NULL pointer dereference (a statement node is NULL; "
                         "see Q11-Q20 in DoWhileStatement() in stmt.py)\n")
        sys.stderr.flush()
        os.kill(os.getpid(), signal.SIGSEGV)
        sys.exit(139)
    last.next = stmt
    return stmt


def GlobalDeclStatement() -> AstStmtNodePtr:
    """
    GlobalDeclStatement:
        Declaration ;
    """
    if IS_PREFIX_OF_DECL(lex.curToken.kind):
        # declaration ;
        decl = CreateStmtNode(TK_GLOBAL_DECL_STMT)
        decl.expr = Declaration()
        Expect(TK_SEMICOLON)
        return decl
    else:
        _Error("'long' expected")
        return None


def GlobalDeclStatements() -> AstStmtNode:
    """
    GlobalDeclStatements:
        GlobalDeclStatement  GlobalDeclStatement  ...  GlobalDeclStatement
    """
    decls = CreateStmtNode(TK_GLOBAL_DECL_STMTS)
    last: AstStmtNodePtr = decls
    while IS_PREFIX_OF_DECL(lex.curToken.kind):
        last = _AppendStmt(last, GlobalDeclStatement())
    return decls


def HandleOneLocalDecl(pNode: Optional[AstExprNode]) -> None:
    """Save the local declaration in current function definition (i.e., GetCurFuncDef())"""
    if pNode and pNode.op == TK_ID:
        # FIXME:
        #     need to check whether there are redefinitions of local variables
        func = funcmod.GetCurFuncDef()
        var = AstExprNode(op=TK_ID, value=pNode.value.copy())
        # minus offset for local variables
        var.offset = AllocFrameOffset()
        func.local_vars.append(var)
        func.local_vars_cnt += 1


def ExpressionStatement() -> AstStmtNodePtr:
    """
    ExpressionStatement:
          ID = Expression;
          ID (Expression, Expression, ..., Expression);
          Declaration;
    """
    if lex.curToken.kind == TK_ID:
        res_stmt = None
        savedToken = lex.curToken
        lex.NEXT_TOKEN()
        if lex.curToken.kind == TK_ASSIGN:
            # id = expression;
            assign = CreateStmtNode(TK_ASSIGN)
            assign.kids[0] = CreateAstExprNode(TK_ID, savedToken.value, None, None)
            lex.NEXT_TOKEN()
            assign.expr = Expression()
            res_stmt = assign
        elif lex.curToken.kind == TK_LPAREN:
            # FUNCTION CALL
            # id (expr, expr, ...)
            call = CreateStmtNode(TK_CALL)
            call.expr = FunctionCallExpression(savedToken)
            res_stmt = call
        else:
            _Error("'=' expected")
        Expect(TK_SEMICOLON)
        return res_stmt
    elif IS_PREFIX_OF_DECL(lex.curToken.kind):  # allow local variables: long var;
        # declaration ;
        decl = CreateStmtNode(TK_LOCAL_DECL_STMT)
        decl.expr = Declaration()
        Expect(TK_SEMICOLON)
        HandleOneLocalDecl(decl.expr)
        return decl
    else:
        _Error("'id' or 'long' expected")
        return None


def IfStatement() -> AstStmtNode:
    """
    IfStatement:
       if (Expression) Statement
       if (Expression) Statement else Statement

    Semantics:

       (1)  if(Expression) Statement_1 else Statement_2

               if(!Expression)
                   goto label_false

               Statement_1
               goto label_next

       label_false:  //  this label is saved in IfStatement.kids[0]
               Statement_2

       label_next:   //  this label is saved in IfStatement.kids[1]
               ...

       (2)  if(Expression) Statement

               if(!Expression)
                   goto label_next
               Statement
       label_next:   // this label is saved in IfStatement.kids[0]
               ...
    """
    ifStmt = CreateStmtNode(TK_IF)
    Expect(TK_IF)
    Expect(TK_LPAREN)
    ifStmt.expr = Expression()
    Expect(TK_RPAREN)

    ifStmt.thenStmt = Statement()
    ifStmt.kids[0] = CreateLabelNode()
    if lex.curToken.kind == TK_ELSE:
        lex.NEXT_TOKEN()
        ifStmt.elseStmt = Statement()
        # label for the statement after if-statement
        ifStmt.kids[1] = CreateLabelNode()
    return ifStmt


def WhileStatement() -> AstStmtNode:
    """
    WhileStatement:
        while (Expression) Statement

    Semantics:

          label_begin:         // saved in WhileStatement.kids[0]

                if(!Expression)
                    goto    label_next

                Statement

                goto label_begin

          label_next:         //  saved in WhileStatement.kids[1]
                ...
    """
    whileStmt = CreateStmtNode(TK_WHILE)

    whileStmt.kids[0] = CreateLabelNode()
    Expect(TK_WHILE)
    Expect(TK_LPAREN)
    whileStmt.expr = Expression()
    Expect(TK_RPAREN)
    whileStmt.thenStmt = Statement()
    # label for the statement after while
    whileStmt.kids[1] = CreateLabelNode()
    return whileStmt


def DoWhileStatement() -> AstStmtNodePtr:
    """
    DoWhileStatement:
          do Statement while (Expression);

    Semantics:
         label_begin:     // saved in DoWhileStatement.kids[0]

             Statement

             if(Expression)
                 goto label_begin

         label_next:     //  saved in DoWhileStatement.kids[1]
             ....
    """
    doWhileStmt: AstStmtNodePtr = None

    # Create a sub-tree for the do-while statement.
    # It is similar with the code in WhileStatement().
    #
    # Q11. call CreateStmtNode(TK_DO) to create an AST node and save the return value in doWhileStmt
    # Q12. call Expect() to match TK_DO in the input file
    # Q13. call CreateLabelNode() to create an AST node for label_begin, and save the return value in doWhileStmt.kids[0]
    # Q14. call Statement() to create an AST node for the Statement, and save the return value in doWhileStmt.thenStmt
    # Q15. call Expect() to match TK_WHILE in the input file
    # Q16. call Expect() to match TK_LPAREN in the input file
    # Q17. call Expression() to create an AST node for the Expression in do-while, and save the return value in doWhileStmt.expr.
    # Q18. call Expect() to match TK_RPAREN in the input file
    # Q19. call Expect() to match TK_SEMICOLON in the input file
    # Q20. call CreateLabelNode() to create an AST node for label_next, and save the return value in doWhileStmt.kids[1]

    ####################################################################################
    #
    #    Please read the above comments first and then complete the following code (Q11-Q20).
    #
    ####################################################################################

    # Q11. ___________________
    # Q12. ___________________
    # Q13. ___________________
    # Q14. ___________________
    # Q15. ___________________
    # Q16. ___________________
    # Q17. ___________________
    # Q18. ___________________
    # Q19. ___________________
    # Q20. ___________________

    return doWhileStmt


def CompoundStatement() -> AstStmtNode:
    """
    CompoundStatement:
        {Statement  Statement   ...  Statement}

    Semantics:
        The list of statements is saved in CompoundStatement.next.
    """
    comStmt = CreateStmtNode(TK_COMPOUND)
    last: AstStmtNodePtr = comStmt

    Expect(TK_LBRACE)
    while isPrefixOfStatement(lex.curToken.kind):
        last = _AppendStmt(last, Statement())
    Expect(TK_RBRACE)
    return comStmt


def IOStatement(tk: int) -> AstStmtNode:
    """
    IOStatement:

        output(ID);
        input(ID);
    """
    ioStmt = CreateStmtNode(tk)
    Expect(tk)
    Expect(TK_LPAREN)
    if lex.curToken.kind == TK_ID:
        ioStmt.expr = CreateAstExprNode(lex.curToken.kind, lex.curToken.value, None, None)
        lex.NEXT_TOKEN()
    else:
        _Error("'id' expected")
    Expect(TK_RPAREN)
    Expect(TK_SEMICOLON)
    return ioStmt


def ReturnStatement() -> AstStmtNode:
    """
    ReturnStatement:
        return Expresion;
    """
    returnStmt = CreateStmtNode(TK_RETURN)
    Expect(TK_RETURN)
    returnStmt.expr = Expression()
    # FIXME: allocate a temporary for the return value
    # returnStmt.expr.offset = AllocFrameOffset()
    Expect(TK_SEMICOLON)
    return returnStmt


def Statement() -> AstStmtNodePtr:
    """
    Statement:
          IfStatement
          WhileStatement
          DoWhileStatement
          CompoundStatement
          ExpressionStatement
          IOStatement
          ReturnStatement
    """
    kind = lex.curToken.kind
    if kind == TK_IF:
        return IfStatement()
    elif kind == TK_WHILE:
        return WhileStatement()
    elif kind == TK_DO:
        return DoWhileStatement()
    elif kind == TK_LBRACE:
        return CompoundStatement()
    elif kind in (TK_ID, TK_INT):
        return ExpressionStatement()
    elif kind in (TK_INPUT, TK_OUTPUT):
        return IOStatement(kind)
    elif kind == TK_RETURN:
        return ReturnStatement()
    assert False
    return None


def EmitStatementNode(stmt: AstStmtNodePtr) -> None:
    """Generate assembly code for a statement"""
    if not stmt:
        return
    op = stmt.op
    if op == TK_IF:
        # Refer to comments for IfStatement()
        if stmt.kids[0] and stmt.kids[1]:
            EmitAstExprNode(stmt.expr)
            EmitComments("\n")
            EmitIR("# start of if(%s) {} else {}", GetNodeNameInIR(stmt.expr))
            EmitIR("# if(!%s) goto %s", GetNodeNameInIR(stmt.expr), stmt.kids[0].value.name)
            EmitAssembly("cmpq $0, %s", GetNodeNameInAssembly(stmt.expr))
            EmitAssembly("je %s", stmt.kids[0].value.name)
            EmitStatementNode(stmt.thenStmt)
            EmitIR("# goto %s", stmt.kids[1].value.name)
            EmitAssembly("jmp %s", stmt.kids[1].value.name)
            EmitComments("\n")
            EmitIR("# else")
            EmitLabel("%s:", stmt.kids[0].value.name)
            EmitStatementNode(stmt.elseStmt)
            EmitIR("# end of if(%s) {} else {}", GetNodeNameInIR(stmt.expr))
            EmitLabel("%s:", stmt.kids[1].value.name)
        else:
            EmitComments("\n")
            EmitIR("# start of if(%s) {}", GetNodeNameInIR(stmt.expr))
            EmitIR("# if(!%s) goto %s", GetNodeNameInIR(stmt.expr), stmt.kids[0].value.name)
            EmitAstExprNode(stmt.expr)
            EmitAssembly("cmpq $0, %s", GetNodeNameInAssembly(stmt.expr))
            EmitAssembly("je %s", stmt.kids[0].value.name)
            EmitStatementNode(stmt.thenStmt)
            EmitIR("# end of if(%s) {}", GetNodeNameInIR(stmt.expr))
            EmitLabel("%s:", stmt.kids[0].value.name)
    elif op == TK_DO:
        # Refer to comments for DoWhileStatement()
        EmitComments("\n")
        EmitIR("# start of do {} while (%s);", GetNodeNameInIR(stmt.expr))
        EmitLabel("%s:", stmt.kids[0].value.name)
        EmitStatementNode(stmt.thenStmt)
        EmitAstExprNode(stmt.expr)
        EmitComments("\n")
        EmitIR("# if(%s) goto %s", GetNodeNameInIR(stmt.expr), stmt.kids[0].value.name)
        EmitAssembly("cmpq $0, %s", GetNodeNameInAssembly(stmt.expr))
        EmitAssembly("jne %s", stmt.kids[0].value.name)
        EmitComments("\n")
        EmitIR("# end of do {} while(%s)", GetNodeNameInIR(stmt.expr))
        EmitLabel("%s:", stmt.kids[1].value.name)
    elif op == TK_WHILE:
        # Refer to comments for WhileStatement()
        EmitComments("\n")
        EmitIR("# start of while (%s) {}", GetNodeNameInIR(stmt.expr))
        EmitLabel("%s:", stmt.kids[0].value.name)
        EmitAstExprNode(stmt.expr)
        EmitIR("# if(!%s) goto %s", GetNodeNameInIR(stmt.expr), stmt.kids[1].value.name)
        EmitAssembly("cmpq $0, %s", GetNodeNameInAssembly(stmt.expr))
        EmitAssembly("je %s", stmt.kids[1].value.name)
        EmitComments("\n")
        EmitStatementNode(stmt.thenStmt)
        EmitComments("\n")
        EmitIR("# goto %s", stmt.kids[0].value.name)
        EmitAssembly("jmp %s", stmt.kids[0].value.name)
        EmitComments("\n")
        EmitIR("# end of while(%s) do {}", GetNodeNameInIR(stmt.expr))
        EmitLabel("%s:", stmt.kids[1].value.name)
    elif op == TK_COMPOUND:
        # {Statement Statement ... Statement}
        while stmt.next:
            EmitStatementNode(stmt.next)
            stmt = stmt.next
    elif op == TK_GLOBAL_DECL_STMTS:  # global variables
        while stmt.next:
            EmitGlobalDeclarationNode(stmt.next.expr)
            stmt = stmt.next
    elif op == TK_ASSIGN:  # id = expression;
        EmitAstExprNode(stmt.expr)
        if stmt.kids[0] and stmt.expr:
            EmitIR("# %s = %s;", GetNodeNameInIR(stmt.kids[0]), GetNodeNameInIR(stmt.expr))
            EmitAssembly("movq %s, %%rax", GetNodeNameInAssembly(stmt.expr))
            EmitAssembly("movq %%rax, %s", GetNodeNameInAssembly(stmt.kids[0]))
    elif op == TK_INPUT:  # input(id);
        # Example:
        #
        #   leaq .input_fmtstr, %rdi
        #   leaq a, %rsi
        #   movq $0, %rax
        #   call scanf
        EmitIR("# input(%s);", GetNodeNameInIR(stmt.expr))
        EmitAssembly("leaq %s, %%rdi", INPUT_FORMAT_STR_NAME)
        EmitAssembly("leaq %s, %%rsi", GetNodeNameInAssembly(stmt.expr))
        EmitAssembly("movq $0, %%rax")
        EmitAssembly("call scanf")
    elif op == TK_OUTPUT:  # output(id);
        # Example:
        #
        #   leaq .output_fmtstr, %rdi
        #   movq a, %rsi
        #   movq $0, %rax      // No floating point numbers in SCC
        #   call printf
        EmitIR("# output(%s);", GetNodeNameInIR(stmt.expr))
        EmitAssembly("leaq %s, %%rdi", OUTPUT_FORMAT_STR_NAME)
        EmitAssembly("movq %s, %%rsi", GetNodeNameInAssembly(stmt.expr))
        EmitAssembly("movq $0, %%rax")
        EmitAssembly("call printf")
    elif op == TK_CALL:  # function call:  f(expr, expr, ...);
        # Refer to
        #      FunctionCallExpression() in expr.py
        #      ExpressionStatement() in stmt.py
        EmitAstExprNode(stmt.expr)
    elif op == TK_RETURN:  # return expression;
        EmitAstExprNode(stmt.expr)
        EmitIR("# return %s;", GetNodeNameInIR(stmt.expr))
        EmitComments("# Save current function's return value %s in register rax",
                     GetNodeNameInIR(stmt.expr))
        EmitAssembly("movq %s, %%rax", GetNodeNameInAssembly(stmt.expr))
