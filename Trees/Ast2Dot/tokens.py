"""Token kinds and token names.

Python port of tokens.txt. In C, tokens.txt is included twice with different
definitions of the TOKEN(kind, name) macro (an "X-macro"), once to build the
TokenKind enum and once to build the tokenNames[] array.
Here, TOKENS is the single list both are generated from (see lex.py).
"""

#  Token Kind, Token Name
TOKENS: list[tuple[str, str]] = [
    # TK_NA,  Not Available,just place-holder
    ("TK_NA", "NotAvailable"),
    ("TK_ADD", "+"),
    ("TK_SUB", "-"),
    ("TK_MUL", "*"),
    ("TK_DIV", "/"),
    # number
    ("TK_NUM", "num"),
    # open/left parenthesis
    ("TK_LPAREN", "("),
    # close/right parenthesis
    ("TK_RPAREN", ")"),
    # end of file
    ("TK_EOF", "EOF"),
]
