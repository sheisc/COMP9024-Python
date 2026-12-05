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


def selection_sort(ptr: list[int], left: int, right: int, n: int) -> None:
    global img_count
    for i in range(n - 1):
        # Elements: ptr[i], ptr[i+1], ...,  ptr[n-1]
        min_index = i
        array_gen_one_image("SelectionSort", "images/SelectionSort", img_count, ptr, n, i, n - 1, i)
        img_count += 1
        for j in range(i + 1, n):
            if ptr[j] < ptr[min_index]:
                min_index = j

        array_gen_one_image("SelectionSort", "images/SelectionSort", img_count, ptr, n, i, n - 1, min_index)
        img_count += 1
        swap(ptr, i, min_index)
        array_gen_one_image("SelectionSort", "images/SelectionSort", img_count, ptr, n, i, n - 1, i)
        img_count += 1


def test_selection_sort() -> None:
    global img_count
    arr = [30, 50, 20, 10, 60, 40]
    # calculate the number of elements
    length = len(arr)

    array_gen_one_image("SelectionSort", "images/SelectionSort", img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("Before sorting:")
    print_array(arr, length)

    selection_sort(arr, 0, length - 1, length)

    array_gen_one_image("SelectionSort", "images/SelectionSort", img_count,
                        arr, length, -1, -1, -1)
    img_count += 1

    print("After sorting:")
    print_array(arr, length)
