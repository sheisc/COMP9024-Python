from array2dot import array_gen_one_image

SORT_ALG_NAME = "BubbleSort"

img_count = 0


def swap(arr: list[int], a: int, b: int) -> None:
    """
    Swap the values of the two elements arr[a] and arr[b].
    (In C, Swap(int *pa, int *pb) receives two pointers; in Python we pass the list and two indices.)
    """
    tmp = arr[a]
    arr[a] = arr[b]
    arr[b] = tmp


def print_array(ptr: list[int], n: int) -> None:
    """
    Print the values of the first n elements of the list ptr:

        ptr[0],  ptr[1],    ptr[2],    ...,  ptr[n-1]
    """
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def bubble_sort(ptr: list[int], n: int) -> None:
    """
    Bubble sort the n numbers in ptr.
    The elements are sorted in an ascending order (from the least to the greatest).
    """
    global img_count
    #   1. i_max represents the max value of i in a pass
    #         (in the following "if ptr[i] > ptr[i+1]")
    #
    #   2. (n-1) passes needed in Bubble Sort
    for i_max in range(n - 2, -1, -1):  # (n-1) passes

        # print() is quite useful in observing the behavior of a program
        print(f"............... iMax = {i_max} ...............\n")
        print_array(ptr, i_max + 2)
        print("\n")

        # i is in [0, i_max] in the current pass
        for i in range(i_max + 1):
            array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                                ptr, n, 0, i_max + 1, i)
            img_count += 1

            if ptr[i] > ptr[i + 1]:
                swap(ptr, i, i + 1)
                print(f"After swapping ptr[{i}] and ptr[{i + 1}]:")
                print_array(ptr, i_max + 2)
                print()

                array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                                    ptr, n, 0, i_max + 1, i)
                img_count += 1


def test_bubble_sort() -> None:
    global img_count
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)
    bubble_sort(arr, length)
    print("After sorting:")
    print_array(arr, length)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1
