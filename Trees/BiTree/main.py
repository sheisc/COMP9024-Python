from expr import expression, eval_expression, release_ast_expr


def main() -> None:
    # Create a binary tree
    expr = expression()

    # Perform a postorder traversal of the binary tree
    result = eval_expression(expr)

    # Output the result
    print(f"\n9000 + (6 * 4) == {result}")

    # Free the heap memory (done by the garbage collector in Python)
    release_ast_expr(expr)


if __name__ == "__main__":
    main()
