import sys


def error(fmt: str, *args) -> None:
    """Print a C-printf-style error message to stderr and exit(-1)."""
    sys.stderr.write((fmt % args if args else fmt) + "\n")
    sys.stderr.flush()
    sys.exit(255)  # exit(-1) in C gives the exit status 255
