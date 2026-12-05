import os  # os.system(), os.fork(), os.execlp(), os.waitpid()
import sys  # sys.stdin

"""
    In the command line:
    $ man fgets

    //////////////////////////////////////////////////////////////////////////
    char *fgets(char *s, int size, FILE *stream);
    DESCRIPTION
    fgets()  reads in at most one less than size characters from stream and
    stores them into the buffer pointed to by s.  Reading  stops  after  an
    EOF  or a newline.  If a newline is read, it is stored into the buffer.
    /////////////////////////////////////////////////////////////////////////
    Python: sys.stdin.readline() behaves similarly (returns "" at EOF, keeps the newline).

    $ man system

    int system(const char *command);
    The  system()  library  function uses fork() to create a child process
    that executes the shell command specified in command using execl()  as
    follows:
        execl("/bin/sh", "sh", "-c", command, (char *) NULL);
    system() returns after the command has been completed.
    Python: os.system() calls the C library function system().
"""

MAX_LINE_LENGTH = 1024

# C: #if 1 ... #else ... #endif  -- select which version of main() to use
USE_SYSTEM = True


def read_command() -> str | None:
    # C: fgets(commandBuf, MAX_LINE_LENGTH, stdin)
    line = sys.stdin.readline(MAX_LINE_LENGTH - 1)
    if line == "":
        return None
    # replace newline with null
    if line.endswith("\n"):
        line = line[:-1]
    return line


def prompt() -> None:
    # flush, so that the prompt is visible before the child process writes its output
    print("% ", end="", flush=True)


def main_system() -> int:
    print("#############################   Simple Shell  ############################")
    print("Press ctrl+c to exit.\n")
    # print prompt
    prompt()
    while (command_buf := read_command()) is not None:
        # On Linux: fork() + execl()
        os.system(command_buf)
        prompt()
    return 0


def main_fork() -> int:
    print("#############################   Simple Shell  ############################")
    print("Only supporting commands without any arguments: python3, who, pwd, ls, ...")
    print("Press ctrl+c to exit.\n")
    # print prompt
    prompt()
    while (command_buf := read_command()) is not None:
        try:
            pid = os.fork()
        except OSError:
            print("fork error", file=sys.stderr)
        else:
            if pid == 0:  # child process
                try:
                    os.execlp(command_buf, command_buf)
                    # os.execl("/bin/sh", "sh", "-c", command_buf)
                except OSError:
                    pass
                print(f"couldn't execute: {command_buf}", file=sys.stderr)
                os._exit(127)
            else:  # parent process
                try:
                    os.waitpid(pid, 0)
                except OSError:
                    print("waitpid error", file=sys.stderr)
        prompt()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main_system() if USE_SYSTEM else main_fork())
    except KeyboardInterrupt:  # ctrl+c: exit quietly like the C program
        raise SystemExit(130)
