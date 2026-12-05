"""The lexer (scanner) of scc (port of src/lex.h, src/lex.c and src/tokens.txt)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, IO, Optional

import error

# Max length of an identifier (e.g., a function or variable name)
MAX_ID_LEN = 127

# end of file
SCC_EOF = -1

# Different token kinds (src/tokens.txt in the C version).
# Like the C enum TokenKind: TK_NA = 0, TK_ADD = 1, ...
# TK_NA,  Not Available, just place-holder
TK_NA = 0
TK_ADD = 1
TK_SUB = 2
TK_MUL = 3
TK_DIV = 4
TK_ID = 5
TK_COMMA = 6
TK_NUM = 7
TK_INT = 8
TK_LPAREN = 9
TK_RPAREN = 10
TK_LBRACKET = 11
TK_RBRACKET = 12
TK_EOF = 13
TK_LBRACE = 14
TK_RBRACE = 15
TK_ASSIGN = 16
TK_SEMICOLON = 17
TK_IF = 18
TK_ELSE = 19
TK_WHILE = 20
TK_RETURN = 21
TK_DO = 22
# In fact, we need to define AstNodeKind for AstNode, not TokenKind here.
# But to keep it simple, we do use TokenKind for AstNode->op.
TK_ARRAY = 23
TK_FUNCTION = 24
TK_POINTER = 25
TK_COMPOUND = 26
TK_GLOBAL_DECL_STMT = 27
TK_LOCAL_DECL_STMT = 28
TK_LABEL = 29
TK_INPUT = 30
TK_OUTPUT = 31
TK_GLOBAL_DECL_STMTS = 32
TK_CALL = 33
TK_FUNC = 34

# token names, indexed by token kind
tokenNames: list[str] = [
    "",  # TK_NA
    "+",  # TK_ADD
    "-",  # TK_SUB
    "*",  # TK_MUL
    "/",  # TK_DIV
    "id",  # TK_ID
    ",",  # TK_COMMA
    "num",  # TK_NUM
    "long",  # TK_INT
    "(",  # TK_LPAREN
    ")",  # TK_RPAREN
    "[",  # TK_LBRACKET
    "]",  # TK_RBRACKET
    "EOF",  # TK_EOF
    "{",  # TK_LBRACE
    "}",  # TK_RBRACE
    "=",  # TK_ASSIGN
    ";",  # TK_SEMICOLON
    "if",  # TK_IF
    "else",  # TK_ELSE
    "while",  # TK_WHILE
    "return",  # TK_RETURN
    "do",  # TK_DO
    "[]",  # TK_ARRAY
    "()",  # TK_FUNCTION
    "*",  # TK_POINTER
    "{}",  # TK_COMPOUND
    "globalDeclStmt",  # TK_GLOBAL_DECL_STMT
    "localDeclStmt",  # TK_LOCAL_DECL_STMT
    "label",  # TK_LABEL
    "input",  # TK_INPUT
    "output",  # TK_OUTPUT
    "globalDeclStmts",  # TK_GLOBAL_DECL_STMTS
    "call",  # TK_CALL
    "func",  # TK_FUNC
]

# FIXME: consistency with the token table
keywords: list[tuple[int, str]] = [
    (TK_INT, "long"), (TK_IF, "if"),
    (TK_ELSE, "else"), (TK_WHILE, "while"),
    (TK_INPUT, "input"), (TK_OUTPUT, "output"),
    (TK_RETURN, "return"), (TK_DO, "do"),
]


@dataclass
class Value:
    """token value"""
    # name for id, e.g, "year"
    name: str = ""
    # value of an integer, e.g., 2024
    numVal: int = 0

    def copy(self) -> "Value":
        return Value(self.name, self.numVal)


@dataclass
class Token:
    """
    A token is like an English word.
    But a token = (token kind, token value)
    For example, 300 and 400 are of the same token kind (i.e., TK_NUM),
    but with different values.
    """
    kind: int = 0
    value: Value = field(default_factory=Value)


@dataclass
class SccIOFileInfo:
    """A structure for describing the input/output file information."""
    # e.g., "./tests/Factorial.scc"
    inputFileName: str = ""
    # current line in the open sccSrcFile (e.g., "./tests/Factorial.scc")
    curLine: int = 0
    # e.g., sccSrcFile = open("./tests/Factorial.scc", "rb")
    sccSrcFile: Optional[IO[bytes]] = None
    # sccAssemblyFile = open("./tests/Factorial.scc.s", "w")
    sccAssemblyFile: Optional[IO[str]] = None


# A function type for getting the next char (int code, or SCC_EOF)
NEXT_CHAR_FUNC = Callable[[], int]


# Default function for get next char.
def defaultNextChar() -> int:
    return SCC_EOF


sccIOFileInfo = SccIOFileInfo()
curChar: int = ord(" ")
NextChar: NEXT_CHAR_FUNC = defaultNextChar
# The global variable curToken (C: extern Token curToken;)
curToken: Token = Token()


def _isalpha(ch: int) -> bool:   # C's isalpha() in the "C" locale
    return (65 <= ch <= 90) or (97 <= ch <= 122)


def _isdigit(ch: int) -> bool:
    return 48 <= ch <= 57


def _isalnum(ch: int) -> bool:
    return _isalpha(ch) or _isdigit(ch)


def _to_long(n: int) -> int:
    """Wrap around like a 64-bit signed long in C (overflow is not checked)."""
    n &= (1 << 64) - 1
    return n - (1 << 64) if n >= (1 << 63) else n


def GetKeywordKind(id: str) -> int:
    """
    If @id is a keyword in scc (see keywords[] in lex.py)
      return its kind (such as TK_INT, TK_IF, TK_WHILE, ...)
    else
      @id is a TK_ID.
    """
    for kind, name in keywords:
        if id == name:
            return kind
    return TK_ID


# Test whether ch is a white space character
def IsWhiteSpace(ch: int) -> bool:
    return ch in (32, 9, 10, 13)


def GetTokenKindOfChar(ch: int) -> int:
    """Get the token kind for a single character such as '+', '-' , ..."""
    for i, name in enumerate(tokenNames):
        if len(name) == 1 and ord(name) == ch:
            return i
    return TK_NA


def GetSccIOFileInfo() -> SccIOFileInfo:
    return sccIOFileInfo


# Get the token name of a token kind
def GetTokenName(tk: int) -> str:
    return tokenNames[tk]


def GetToken() -> Token:
    """Get a token (like an English word, but a token consists of a kind and a value.)"""
    global curChar
    token = Token()
    while True:  # TryAgain:
        # skip white space
        while IsWhiteSpace(curChar):
            if curChar == ord("\n"):
                sccIOFileInfo.curLine += 1
            curChar = NextChar()
        if curChar == SCC_EOF:
            token.kind = TK_EOF
        elif _isalpha(curChar) or curChar == ord("_"):  # id or keyword
            chars = []
            while True:
                chars.append(chr(curChar))
                curChar = NextChar()
                if not ((_isalnum(curChar) or curChar == ord("_")) and len(chars) < MAX_ID_LEN):
                    break
            # The C code overwrites name[0..len-1] of the buffer
            token.value.name = "".join(chars) + token.value.name[len(chars):]
            # check whether it is a keyword or not
            token.kind = GetKeywordKind(token.value.name)
        elif _isdigit(curChar):  # number
            # FIXME:
            #  checking integer overflow;
            #  no "unary plus or minus" yet;
            #  decimal only.
            numVal = 0
            token.kind = TK_NUM
            while True:
                numVal = _to_long(numVal * 10 + (curChar - ord("0")))
                curChar = NextChar()
                if not _isdigit(curChar):
                    break
            token.value.numVal = numVal
            # snprintf(name, MAX_ID_LEN, ...) keeps at most MAX_ID_LEN - 1 chars
            token.value.name = str(numVal)[:MAX_ID_LEN - 1]
        else:  # '+','-','*','/',...
            token.kind = GetTokenKindOfChar(curChar)
            if token.kind != TK_NA:
                token.value.name = chr(curChar) + token.value.name[1:]
                curChar = NextChar()
                # It is a line comment "//" when two '/' found.
                if token.kind == TK_DIV and curChar == ord("/"):
                    # skip the comments between "//" and '\n' (or the end of file)
                    while True:
                        curChar = NextChar()
                        if curChar == ord("\n") or curChar == SCC_EOF:
                            break
                    continue  # goto TryAgain
            else:
                file, line = error.src_loc(0)
                error.Error(file, line, "Out of scc's alphabet: char '%c' or '0x%x'",
                            chr(curChar & 0xFF), curChar)
                curChar = NextChar()
                continue  # goto TryAgain
        return token


def NEXT_TOKEN() -> None:
    """Read the next token from the input file and save it in the global variable curToken."""
    global curToken
    curToken = GetToken()


def InitLexer(next: Optional[NEXT_CHAR_FUNC]) -> None:
    """Init our scanner"""
    global NextChar
    if next:
        NextChar = next
    sccIOFileInfo.curLine = 1
