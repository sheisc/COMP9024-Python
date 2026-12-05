"""
                    How to use

    $ python3 main.py

    "3000 + (1000 + 2000) * 2 + 6 * 4"

    t1 = 1000 + 2000
    t2 = t1 * 2
    t0 = 3000 + t2
    t4 = 6 * 4
    t3 = t0 + t4

    eval("3000 + (1000 + 2000) * 2 + 6 * 4") == 9024
"""
import sys

from expr import eval_expression, expression, release_ast_expr
from lex import EOF, TokenKind, expect, init_lexer, next_token

# source code in memory
# src_code = "3000 + (1000 + 2000) * 2 + 6 * 4"
src_code = "9000 + (6 * 4)"

_i = 0


# get the next char from memory
def next_char_from_mem() -> int:
    global _i
    # C strings end with '\0'; in Python we simply check the length
    if _i >= len(src_code):
        return EOF
    ch = ord(src_code[_i])
    _i += 1
    return ch


# Disabled in the C version with "#if 0"
# get the next char from an input file
# def next_char_from_input_file() -> int:
#     ch = sys.stdin.read(1)
#     return ord(ch) if ch else EOF


def main() -> int:
    # The source code to be parsed
    print(f'"{src_code}" \n')
    # Initialize the lexical analysis
    init_lexer(next_char_from_mem)
    # Get the first token
    next_token()
    # Create a tree by parsing the arithmetic expression
    expr = expression()
    expect(TokenKind.TK_EOF)
    # Perform a postorder traversal of the tree
    result = eval_expression(expr)
    # Output the result
    print(f'\neval("{src_code}") == {result}')
    # Free the (emulated) heap memory
    release_ast_expr(expr)
    return 0


if __name__ == "__main__":
    main()
