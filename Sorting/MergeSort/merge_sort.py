from array2dot import array_gen_one_image

SORT_ALG_NAME = "MergeSort"

img_count = 0


def swap(arr: list[int], a: int, b: int) -> None:
    tmp = arr[a]
    arr[a] = arr[b]
    arr[b] = tmp


def print_array(ptr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def do_merge(ptr: list[int], tmp: list[int], left: int, middle: int, right: int, n: int) -> None:
    i = left
    j = middle + 1
    k = left

    # copy dst[] to tmp[]
    for t in range(left, right + 1):
        tmp[t] = ptr[t]
    # merging
    while i <= middle and j <= right:
        if tmp[i] <= tmp[j]:
            ptr[k] = tmp[i]
            i += 1
            k += 1
        else:
            ptr[k] = tmp[j]
            j += 1
            k += 1
    #
    while i <= middle:
        ptr[k] = tmp[i]
        i += 1
        k += 1
    #
    while j <= right:
        ptr[k] = tmp[j]
        j += 1
        k += 1


def recur_merge_sort(ptr: list[int], tmp: list[int], left: int, right: int, n: int) -> None:
    global img_count
    if left < right:
        middle = (left + right) // 2
        recur_merge_sort(ptr, tmp, left, middle, n)

        array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, left, middle, -1)
        img_count += 1

        recur_merge_sort(ptr, tmp, middle + 1, right, n)

        array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, middle + 1, right, -1)
        img_count += 1

        # Post-order traversal
        do_merge(ptr, tmp, left, middle, right, n)


def merge_sort(ptr: list[int], left: int, right: int, n: int) -> None:
    global img_count
    if left < right:
        tmp = [0] * n
        recur_merge_sort(ptr, tmp, left, right, n)

        array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, left, right, -1)
        img_count += 1


def test_merge_sort() -> None:
    global img_count
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)

    merge_sort(arr, 0, length - 1, length)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("After sorting:")
    print_array(arr, length)
