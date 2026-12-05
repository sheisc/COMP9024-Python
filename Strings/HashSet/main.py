import os

from hash_set import (create_hash_set, hash_set_insert, hash_set_contains, hash_set_delete,
                      release_hash_set, gen_one_image)

# keys
words = [
    "ear", "apply", "ape", "apes", "earth",
    "east", "app", "ace", "early", "earl",
    "aces", "apple"
]


def main() -> None:
    count = 0
    p_set = create_hash_set()

    n = len(words)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    for i in range(n):
        hash_set_insert(p_set, words[i])
        gen_one_image(p_set, "OurHashSet", "images/OurHashSet", count)
        count += 1

    key = "earl"

    if hash_set_contains(p_set, key):
        print(f'\tThe HashSet contains "{key}"')

    hash_set_delete(p_set, key)
    gen_one_image(p_set, "OurHashSet", "images/OurHashSet", count)
    count += 1

    print("After HashSetDelete(pSet, key)")
    if not hash_set_contains(p_set, key):
        print(f"\tHashSet doesn't contain \"{key}\"")

    release_hash_set(p_set)


if __name__ == "__main__":
    main()
