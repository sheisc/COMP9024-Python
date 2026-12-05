import os

from hash_map import (create_hash_map, hash_map_put, hash_map_get, hash_map_delete,
                      release_hash_map, gen_one_image)

# keys
words = [
    "ear", "apply", "ape", "apes", "earth",
    "east", "app", "ace", "early", "earl",
    "aces", "apple"
]

# values
meanings = [
    "the sense organ for hearing",
    "put into service",
    "a large primate that lacks a tail",
    "the plural noun of the word ape",
    "the planet on which we live",

    "the eastern part of the world",
    "an application, especially as downloaded by a user to a mobile device",
    "a playing card with a single spot on it",
    "happening or done before the usual or expected time",
    "a British nobleman",

    "the plural noun of the word ace",
    "a round fruit with firm, white flesh and a green, red, or yellow skin"
]


def main() -> None:
    count = 0
    p_map = create_hash_map()

    n = len(words)
    assert n == len(meanings)

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    for i in range(n):
        hash_map_put(p_map, words[i], meanings[i])
        #
        gen_one_image(p_map, "OurHashMap", "images/OurHashMap", count)
        count += 1

    # Demonstrate get and put
    key = words[0]
    value = hash_map_get(p_map, key)
    if value:
        print(f'\nThe meaning of "{key}": {value}')

    print(f'\nUpdating the meaning of "{key}"', end="")
    if value:
        hash_map_put(p_map, key, "The sense organ for hearing")

    value = hash_map_get(p_map, key)
    if value:
        print(f'\nThe meaning of "{key}": {value}')

    key = "earl"
    print(f'\nHashMapDelete(pMap, "{key}")')
    hash_map_delete(p_map, key)

    gen_one_image(p_map, "OurHashMap", "images/OurHashMap", count)
    count += 1

    value = hash_map_get(p_map, key)
    if not value:
        print(f'\nThe hash map does not contain the key "{key}"\n')

    for i in range(n):
        value = hash_map_get(p_map, words[i])
        if not value:
            print(f'\t "{words[i]}" not found')
        else:
            print(f"\t {words[i]}: {value}")

    release_hash_map(p_map)


if __name__ == "__main__":
    main()
