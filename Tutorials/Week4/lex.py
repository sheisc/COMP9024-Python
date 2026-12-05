"""A tiny lexer (Python port of src/lex.c / lex.h).

The C code uses the "X macro" trick: tokens.txt is #included twice with
different definitions of TOKEN(kind, name) to generate both the enum TokenKind
and the array tokenNames[]. Python has no preprocessor, so we read tokens.txt
at import time and build both from it.
"""
from __future__ import annotations

import enum
import os
import re
from dataclasses import dataclass, field
from typing import Callable

from error import error

# Max length of an identifier (e.g., a function or variable name)
MAX_ID_LEN = 127

# end of file (C: EOF)
EOF = -1


def _load_tokens() -> list[tuple[str, str]]:
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokens.txt")
    with open(path) as f:
        return re.findall(r'^\s*TOKEN\(\s*(\w+)\s*,\s*"([^"]*)"\s*\)', f.read(), re.M)


_TOKENS = _load_tokens()

# Different token kinds are defined in tokens.txt, e.g.
#   TK_NA = 0, TK_ADD = 1, TK_SUB = 2, TK_MUL, TK_DIV, TK_NUM, TK_LPAREN, TK_RPAREN, TK_EOF
TokenKind = enum.IntEnum("TokenKind", [kind for kind, _ in _TOKENS], start=0)

_token_names: list[str] = [name for _, name in _TOKENS]


# token value
@dataclass
class Value:
    # e.g, "year", "t0", "t1", "+", "-", "*", "/", "(", ")", ...
    name: str = ""
    # value of an integer, e.g., 2024
    num_val: int = 0


# A token is like an English word.
# But a token = (token kind, token value)
# For example, 300 and 400 are of the same token kind (i.e., TK_NUM),
# but with different values.
@dataclass
class Token:
    kind: TokenKind = TokenKind(0)
    value: Value = field(default_factory=Value)


# function type for getting the next char (C: typedef int (*NEXT_CHAR_FUNC)(void);)
NEXT_CHAR_FUNC = Callable[[], int]


# Default function for get next char.
def _default_next_char() -> int:
    return EOF


_cur_char: int = ord(' ')
_next_char: NEXT_CHAR_FUNC = _default_next_char

# the global variable cur_token (C: Token curToken;)
cur_token: Token = Token()


# Test whether ch is a white space character
def _is_white_space(ch: int) -> bool:
    return ch in (ord(' '), ord('\t'), ord('\n'), ord('\r'))


def _is_digit(ch: int) -> bool:
    return ord('0') <= ch <= ord('9')


# Get the token kind for a single character such as '+', '-' , '*', '/'
# See tokens.txt
def _get_token_kind_of_char(ch: int) -> TokenKind:
    for i, name in enumerate(_token_names):
        if len(name) == 1 and ord(name) == ch:
            return TokenKind(i)
    return TokenKind.TK_NA


# Get the token name of a token kind
def get_token_name(tk: TokenKind) -> str:
    return _token_names[tk]


# Read the next token from the input and save it in the global variable cur_token.
# (C: the macro NEXT_TOKEN)
def next_token() -> None:
    global cur_token
    cur_token = get_token()


def expect(tk: TokenKind) -> None:
    if cur_token.kind == tk:
        next_token()
    else:
        error('"%s" expected', get_token_name(tk))


# Get a token (like an English word, but a token consists of a kind and a value.)
def get_token() -> Token:
    global _cur_char
    token = Token()

    # skip white space
    while _is_white_space(_cur_char):
        _cur_char = _next_char()

    if _cur_char == EOF:  # end of file
        token.kind = TokenKind.TK_EOF
    elif _is_digit(_cur_char):  # number
        # FIXME:
        # checking integer overflow;
        num_val = 0
        token.kind = TokenKind.TK_NUM
        while True:
            num_val = num_val * 10 + (_cur_char - ord('0'))
            _cur_char = _next_char()
            if not _is_digit(_cur_char):
                break
        token.value.num_val = num_val
        token.value.name = str(num_val)
    else:  # '+','-','*','/'
        token.kind = _get_token_kind_of_char(_cur_char)
        if token.kind != TokenKind.TK_NA:
            token.value.name = chr(_cur_char)
            _cur_char = _next_char()
        else:
            error("Out of our alphabet: char '%c' or '0x%x'", chr(_cur_char), _cur_char)
    return token


# Init our scanner
def init_lexer(next_func: NEXT_CHAR_FUNC | None) -> None:
    global _next_char
    if next_func:
        _next_char = next_func
