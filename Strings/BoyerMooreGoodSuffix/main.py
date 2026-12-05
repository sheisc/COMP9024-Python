import os

from boyer_moore import boyer_moore_good_suffix


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    text = "acaadaaaababaaba"
    pattern = "aaba"
    boyer_moore_good_suffix(pattern, text)

    text = "aaaabaaaa"
    pattern = "aaa"
    boyer_moore_good_suffix(pattern, text)

    boyer_moore_good_suffix("aabaabaab", "aaaabaaaabaabaabaa")

    boyer_moore_good_suffix("caba", "ddcabacc")


if __name__ == "__main__":
    main()
