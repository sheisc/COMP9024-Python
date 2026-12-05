from array2dot import array_gen_one_image

SORT_ALG_NAME = "CountSort"

img_count = 0


def print_array(ptr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def count_sort(ptr: list[int], left: int, right: int, n: int) -> None:
    global img_count
    max_val = ptr[0]
    assert max_val >= 0
    for i in range(1, n):
        assert ptr[i] >= 0
        if ptr[i] > max_val:
            max_val = ptr[i]

    # init counters (malloc() + a loop setting them to 0 in C)
    counters = [0] * (max_val + 1)

    # counting
    for i in range(n):
        val = ptr[i]
        counters[val] += 1

    # save the sorted elements in ptr
    k = 0
    for i in range(max_val + 1):
        count = counters[i]
        if count:
            array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, counters, max_val + 1, 0, max_val, i)
            img_count += 1

        while counters[i] > 0:
            ptr[k] = i
            k += 1
            counters[i] -= 1

        if count:
            array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, k, k - count, k - 1, -1)
            img_count += 1
    # counters is released by the garbage collector (free(counters) in C)


def test_count_sort() -> None:
    global img_count
    arr = [3, 5, 2, 1, 6, 4, 3, 5, 2]
    # calculate the number of elements
    length = len(arr)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)

    count_sort(arr, 0, length - 1, length)

    array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("After sorting:")
    print_array(arr, length)
