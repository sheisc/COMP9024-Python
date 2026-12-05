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
import os
import sys

import lex
from expr import bi_tree_gen_one_image, eval_expression, expression, release_ast_expr
from lex import EOF, TokenKind, expect, init_lexer, next_token

# source code in memory
src_code = "3000 + (1000 + 2000) * 2 + 6 * 4"
# src_code = "9000 + (6 * 4)"

_i = 0


def next_char_from_mem() -> int:
    """get the next char from memory"""
    global _i
    # In C, a valid string requires the presence of a terminating "null character" ('\0').
    # Here, we simply check whether we have reached the end of the Python string.
    if _i >= len(src_code):
        return EOF
    ch = ord(src_code[_i])
    _i += 1
    return ch


# get the next char from an input file (disabled with #if 0 in the C code)
# def next_char_from_input_file() -> int:
#     ch = sys.stdin.read(1)
#     return ord(ch) if ch else EOF


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    # The source code to be parsed
    print(f'"{src_code}" \n')
    # Initialize the lexical analysis
    init_lexer(next_char_from_mem)
    # Get the first token
    next_token()
    # Create a tree by parsing the arithmetic expression
    expr = expression()
    expect(TokenKind.TK_EOF)

    bi_tree_gen_one_image(expr, "BiTree", "images/BiTree", 0)

    # Perform a postorder traversal of the tree
    result = eval_expression(expr, expr)
    # Output the result
    print(f'\neval("{src_code}") == {result}')
    # Free the heap memory
    release_ast_expr(expr)


if __name__ == "__main__":
    main()
