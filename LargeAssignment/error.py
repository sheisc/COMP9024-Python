"""Diagnostic messages (port of src/error.c)."""
import os
import sys

import lex

# The definition of a global variable (a module-level variable in Python).
ErrorCount: int = 0


def src_loc(depth: int = 1) -> tuple[str, int]:
    """Python stand-in for C's __FILE__ and __LINE__: the caller's file and line."""
    frame = sys._getframe(depth + 1)
    return "./" + os.path.basename(frame.f_code.co_filename), frame.f_lineno


def Error(sccFile: str, sccLine: int, fmt: str, *args) -> None:
    """
    Generate diagnostic messages as follows:

    Reported by (./stmt.py, 341):   ";" expected in the input file (stdin, 8).

    Reported by (./stmt.py, 341):   ";" expected in the input file (tests/Demo.scc, 8).
    """
    global ErrorCount
    fileInfo = lex.GetSccIOFileInfo()
    ErrorCount += 1
    # Flush pending stdout first, so the order of messages is predictable
    sys.stdout.flush()
    msg = "Reported by (%s, %d):   " % (sccFile, sccLine) + (fmt % args)
    if fileInfo.curLine > 0:
        msg += " in the input file (%s, %d).\n" % (fileInfo.inputFileName, fileInfo.curLine)
    # latin-1 maps chars 0..255 back to the original bytes (like C's '%c')
    sys.stderr.buffer.write(msg.encode("latin-1", errors="replace"))
    sys.stderr.flush()
    # exit(-1) in C gives the exit status 255
    sys.exit(255)
