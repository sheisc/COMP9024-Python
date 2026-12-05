# The Python counterpart of the classic C "Hello World" program.
#
# In C, execution starts at main(); in Python the module is executed top to bottom,
# and the idiom `if __name__ == "__main__":` lets us mimic an explicit main().


def main() -> int:
    print("Hello World.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
