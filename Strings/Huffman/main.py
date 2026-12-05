import os

from huffman import (create_huffman_info_from_text, huffman_encode, huffman_decode,
                     release_huffman_info)


def main() -> None:
    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    text = "Data Structures"
    print(f"Original text: {text}")

    info = create_huffman_info_from_text(text)
    encoded_text = huffman_encode(info, text)
    print(f"Encoded: {encoded_text}")

    decoded_text = huffman_decode(info, encoded_text)
    print(f"Decoded: {decoded_text}")

    release_huffman_info(info)


if __name__ == "__main__":
    main()
