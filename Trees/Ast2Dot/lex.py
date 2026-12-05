"""A tiny lexer (scanner). Python port of lex.c / lex.h."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable, Optional

from error import error
from tokens import TOKENS

# Max length of an identifier (e.g., a function or variable name)
MAX_ID_LEN = 127

# end of file
EOF = -1


@dataclass
class Value:
    """token value"""
    # e.g, "year", "t0", "t1", "+", "-", "*", "/", "(", ")", ...
    name: str = ""
    # value of an integer, e.g., 2024
    num_val: int = 0


# An Enum/Enumeration is a custom data type where users can assign names to
# constant integers. Using enums makes it easier for programmers to learn,
# understand, and maintain the program.
#
#   TK_NA,    // 0  By default, the first item has the value 0. Here, NA stands for Not Available.
#   TK_ADD,   // 1
#   TK_SUB,   // 2
#   ...
#
# Different token kinds are defined in tokens.py
TokenKind = IntEnum("TokenKind", [kind for kind, _ in TOKENS], start=0)
globals().update(TokenKind.__members__)  # TK_ADD, TK_SUB, ... as module-level names

_token_names: list[str] = [name for _, name in TOKENS]


@dataclass
class Token:
    """A token is like an English word.
    But a token = (token kind, token value)
    For example, 300 and 400 are of the same token kind (i.e., TK_NUM),
    but with different values."""
    kind: TokenKind = TokenKind.TK_NA
    value: Value = field(default_factory=Value)


# Define a function type
NEXT_CHAR_FUNC = Callable[[], int]


def _default_next_char() -> int:
    """Default function for get next char."""
    return EOF


_cur_char: int = ord(" ")
_next_char: NEXT_CHAR_FUNC = _default_next_char

# The global variable cur_token (curToken in C).
# Other modules must access it as lex.cur_token (not "from lex import cur_token"),
# because next_token() rebinds it.
cur_token: Token = Token()


def _is_white_space(ch: int) -> bool:
    """Test whether ch is a white space character"""
    return ch in (ord(" "), ord("\t"), ord("\n"), ord("\r"))


def _is_digit(ch: int) -> bool:
    return ord("0") <= ch <= ord("9")


def _get_token_kind_of_char(ch: int) -> TokenKind:
    """Get the token kind for a single character such as '+', '-' , '*', '/'
    See tokens.py"""
    for i, name in enumerate(_token_names):
        if len(name) == 1 and ord(name) == ch:
            return TokenKind(i)
    return TokenKind.TK_NA


def get_token_name(tk: TokenKind) -> str:
    """Get the token name of a token kind"""
    return _token_names[tk]


def next_token() -> None:
    """Read the next token from the input and save it in the global variable cur_token.
    (the NEXT_TOKEN macro in C)"""
    global cur_token
    cur_token = get_token()


def expect(tk: TokenKind) -> None:
    if cur_token.kind == tk:
        next_token()
    else:
        error('"%s" expected', get_token_name(tk))


def get_token() -> Token:
    """Get a token (like an English word, but a token consists of a kind and a value.)"""
    global _cur_char
    token = Token()

    # skip white space
    while _is_white_space(_cur_char):
        _cur_char = _next_char()

    if _cur_char == EOF:  # end of file
        token.kind = TokenKind.TK_EOF
    elif _is_digit(_cur_char):  # number
        num_val = 0
        token.kind = TokenKind.TK_NUM
        while True:
            num_val = num_val * 10 + (_cur_char - ord("0"))
            _cur_char = _next_char()
            if not _is_digit(_cur_char):
                break
        token.value.num_val = num_val
        token.value.name = f"{num_val}"
    else:  # '+','-','*','/'
        token.kind = _get_token_kind_of_char(_cur_char)
        if token.kind != TokenKind.TK_NA:
            token.value.name = chr(_cur_char)
            _cur_char = _next_char()
        else:
            error("Out of our alphabet: char '%c' or '0x%x'", chr(_cur_char), _cur_char)
    return token


def init_lexer(next_func: Optional[NEXT_CHAR_FUNC]) -> None:
    """Init our scanner"""
    global _next_char
    if next_func:
        _next_char = next_func
