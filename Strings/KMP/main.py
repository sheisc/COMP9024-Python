import os

from kmp import kmp_search


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    text = "acaadaaaababaaba"
    pattern = "aaba"
    kmp_search(pattern, text)

    kmp_search("aaa", "aaaabaaaa")

    kmp_search("aabaabaab", "aaaabaaaabaabaabaa")

    kmp_search("caba", "ddcabacc")


if __name__ == "__main__":
    main()
