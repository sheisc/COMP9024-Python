from array2dot import array_gen_one_image

img_count = 0


def swap(arr: list[int], a: int, b: int) -> None:
    tmp = arr[a]
    arr[a] = arr[b]
    arr[b] = tmp


def print_array(ptr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{ptr[i]} ", end="")
    print()


def quick_sort(ptr: list[int], left: int, right: int, n: int) -> None:
    """
    Given an array, one element is chosen and others are partitioned
    into two subsets:
    (1) those less than the partition element
    (2) those greater than or equal to it

    The same process is then applied recursively to the two subsets.

    When a subset has fewer than two elements,
    it doesn't need any sorting; this stops the recursion.
    """
    global img_count
    if left >= right:
        return
    pivot = (left + right) // 2

    array_gen_one_image("QuickSort", "images/QuickSort", img_count, ptr, n, left, right, pivot)
    img_count += 1

    # move partition element to ptr[left]
    swap(ptr, left, pivot)

    array_gen_one_image("QuickSort", "images/QuickSort", img_count, ptr, n, left, right, left)
    img_count += 1

    last = left

    # partitionElement, [smaller elements],  [elements larger or equal to]
    for i in range(left + 1, right + 1):
        if ptr[i] < ptr[left]:
            last += 1
            swap(ptr, last, i)

    array_gen_one_image("QuickSort", "images/QuickSort", img_count, ptr, n, left, right, left)
    img_count += 1

    # [smaller elements],  partitionElement, [elements larger or equal to]
    swap(ptr, left, last)

    array_gen_one_image("QuickSort", "images/QuickSort", img_count, ptr, n, left, right, last)
    img_count += 1
    #
    quick_sort(ptr, left, last - 1, n)
    quick_sort(ptr, last + 1, right, n)


def test_quick_sort() -> None:
    global img_count
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    array_gen_one_image("QuickSort", "images/QuickSort", img_count, arr, length, -1, -1, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)

    quick_sort(arr, 0, length - 1, length)

    print("After sorting:")
    print_array(arr, length)

    array_gen_one_image("QuickSort", "images/QuickSort", img_count, arr, length, -1, -1, -1)
    img_count += 1
