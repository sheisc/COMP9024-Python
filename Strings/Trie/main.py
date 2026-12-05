import os

from trie import (ValueType, create_trie, trie_insert, search_key, longest_prefix_match,
                  release_trie, trie_gen_one_image)

img_count = 1

words = ["ear", "apply", "ape", "apes", "earth",
         "east", "app", "ace", "early", "earl",
         "aces"]

# The meaning of each word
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

    "the plural noun of the word ace"
]


def test_dictionary() -> None:
    global img_count
    t = create_trie()

    n = len(words)
    for i in range(n):
        t = trie_insert(t, words[i], meanings[i])
        trie_gen_one_image(t, "TrieInsert", "images/TrieInsert", img_count)
        img_count += 1

    print("Our dictionary contains the following items:\n")
    for i in range(n):
        found, value = search_key(t, words[i])
        if found:
            print(f"{words[i]}\n\t{value}")
    print()

    new_word = "nullpointer"
    found, value = search_key(t, new_word)
    if not found:
        print(f'Our dictionary does not contain the word "{new_word}"\n')
    else:
        print(f"{new_word}\n\t{value}")
    release_trie(t)


"""
    IP Address Lookup Using Trie

    ------------------------------------------------------
        IP Address (binary)        Action
    ------------------------------------------------------
        1xxxxxxx                   Block
        0xxxxxxx                   Forward
        1111xxxx                   Block and alarm
        000xxxxx                   Forward and alarm
    ------------------------------------------------------
"""

ip_prefix = ["1", "0", "1111", "000"]

actions = ["Block", "Forward", "Block and alarm", "Forward and alarm"]


def test_longest_prefix_match() -> None:
    global img_count
    t = create_trie()
    n = len(ip_prefix)
    for i in range(n):
        t = trie_insert(t, ip_prefix[i], actions[i])
        trie_gen_one_image(t, "TrieInsert", "images/TrieInsert", img_count)
        img_count += 1
    # To be simple, only 8 bits are used here, rather than 32 bits in IPv4
    ip_addrs = ["10000011", "00111111", "11110100", "11111000", "00011111"]
    for addr in ip_addrs:
        found, value = longest_prefix_match(t, addr)
        if found:
            print(f"{addr} ---> {value}")
        else:
            print(f"{addr} ---> NO Action Specified")
    release_trie(t)


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    test_dictionary()
    test_longest_prefix_match()


if __name__ == "__main__":
    main()
