import os

from selection_sort import test_selection_sort


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    test_selection_sort()


if __name__ == "__main__":
    main()
