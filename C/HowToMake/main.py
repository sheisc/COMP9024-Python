# C: #include "myadd.h" / "mysub.h" / "main.h"  ->  Python: import the modules
from myadd import add
from mysub import sub


# int main(int argc, char **argv, char **env)  -> see C/EnvVars (sys.argv, os.environ)
def main() -> int:
    a = 9000
    b = 24
    print("Hello COMP9024")
    print(f"add({a}, {b}) = {add(a, b)}")
    print(f"sub({a}, {b}) = {sub(a, b)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
