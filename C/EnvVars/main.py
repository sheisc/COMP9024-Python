import os  # os.environ, os.getenv(), ...
import sys  # sys.argv

"""
    Suppose we execute "python3 main.py aa bb cc dd".

    In C, main(int argc, char **argv, char **env) receives the command line arguments
    and the environment variables as NULL-terminated arrays of (char *).
    In Python, they are available as:

    ///////////////// Command Line Arguments ///////////////////////

    sys.argv  ------>  ["main.py", "aa", "bb", "cc", "dd"]      (a list of str)
                         argv[0]                    argv[argc-1]

    ///////////////// Environment Variables ///////////////////////

    os.environ ----->  {"SHELL": "/bin/bash", ...}             (a mapping of str -> str)

    (The C version prints "./main" as argv[0]; Python reports the script name.)
"""


def main(argv: list[str], env: dict[str, str]) -> int:
    print("\n\n*************** COMP9024 TestEnvironment() ***************\n")

    # print the command-line arguments
    print()
    argc = len(argv)
    print(f"argc = {argc}\n")
    for i in range(argc):
        print(f"argv[{i}] = {argv[i]}")

    # print the command-line arguments in another way (C: walk the char ** until NULL)
    print()
    it = iter(argv)
    for s in it:
        print(s)

    # print all the environment variables (passed to this program by the shell)
    print("\n")
    for name, value in env.items():
        print(f"{name}={value}")

    #
    print()
    name = os.getenv("HOME")
    shell = os.getenv("SHELL")
    if name is not None and shell:
        print(f"Your HOME directory is {name}.\nYour SHELL is {shell}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv, dict(os.environ)))
