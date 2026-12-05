import os

from bitree import create_binary_tree, gen_one_image, release_binary_tree


def main() -> None:
    # Create a binary tree
    root = create_binary_tree()

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")
    # generate one image
    gen_one_image(root, "OurBiTree", "images/OurBiTree", 0)

    # Free the heap memory
    release_binary_tree(root)


if __name__ == "__main__":
    main()
