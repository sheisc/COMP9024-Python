from heap2dot import heap_gen_one_image

SORT_ALG_NAME = "HeapSort"

img_count = 0


def swap(arr: list[int], a: int, b: int) -> None:
    tmp = arr[a]
    arr[a] = arr[b]
    arr[b] = tmp


def print_array(ptr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def heapify(ptr: list[int], n: int, i: int) -> None:
    """
    Heapify a subtree at index i.
    """
    max_index = i

    left_index = 2 * i + 1
    right_index = 2 * i + 2

    # left child
    if left_index < n and ptr[left_index] > ptr[max_index]:
        max_index = left_index

    # right child
    if right_index < n and ptr[right_index] > ptr[max_index]:
        max_index = right_index

    if i != max_index:
        # Now the max value is at index i
        swap(ptr, i, max_index)
        # Recursively heapify the sub-subtree at max_index
        heapify(ptr, n, max_index)


def heap_sort(ptr: list[int], n: int) -> None:
    global img_count
    #   build a max heap
    #
    #   (n / 2 - 1) * 2 + 1  = n - 1,  the index of the last element
    for i in range(n // 2 - 1, -1, -1):
        heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, i)
        img_count += 1
        heapify(ptr, n, i)
        heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, n, i)
        img_count += 1

    for i in range(n - 1, 0, -1):
        # move the max value to the end
        swap(ptr, 0, i)
        heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, i + 1, 0)
        img_count += 1

        heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, i, 0)
        img_count += 1
        # heapify the tree at index 0, with i elements
        heapify(ptr, i, 0)
        heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, ptr, i, 0)
        img_count += 1


def test_heap_sort() -> None:
    global img_count
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, arr, length, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)

    heap_sort(arr, length)

    heap_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, arr, length, -1)
    img_count += 1

    print("After sorting:")
    print_array(arr, length)
