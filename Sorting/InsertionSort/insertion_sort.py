from array2dot import array_gen_one_image

SORT_ALG_NAME = "InsertionSort"

img_count = 0


def swap(arr: list[int], a: int, b: int) -> None:
    tmp = arr[a]
    arr[a] = arr[b]
    arr[b] = tmp


def print_array(ptr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def insertion_sort(ptr: list[int], n: int) -> None:
    global img_count
    for i in range(1, n):
        cur_value = ptr[i]
        ins_pos = i
        array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, 0, i, i)
        img_count += 1
        j = i - 1
        while j >= 0 and ptr[j] > cur_value:
            ptr[j + 1] = ptr[j]
            ins_pos = j
            j -= 1
        ptr[ins_pos] = cur_value
        array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, 0, i, ins_pos)
        img_count += 1


def test_insertion_sort() -> None:
    global img_count
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)

    insertion_sort(arr, length)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("After sorting:")
    print_array(arr, length)
