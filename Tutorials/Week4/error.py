"""Python port of src/error.c"""
import sys


def error(fmt: str, *args) -> None:
    """Print a printf-style message to stderr and exit(-1)."""
    sys.stderr.write(fmt % args if args else fmt)
    sys.stderr.write("\n")
    sys.exit(-1 & 0xFF)  # exit(-1) in C gives exit status 255
