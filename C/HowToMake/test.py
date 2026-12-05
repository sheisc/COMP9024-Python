# Python analogue of test.c (used in README to show the preprocessor: __LINE__, __FILE__, macros)
import inspect

line_number: int = 0
file_name: str = ""
THIS_YEAR = 2024  # C: #define THIS_YEAR 2024 (Python has no preprocessor; a constant by convention)


def main() -> int:
    global line_number, file_name
    year = THIS_YEAR
    line_number = inspect.currentframe().f_lineno  # C: __LINE__
    file_name = __file__  # C: __FILE__
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
