from array2dot import array_gen_one_image

SORT_ALG_NAME = "RadixSort"

# DEFAULT_RADIX can be 2, 8, 10, ...
DEFAULT_RADIX = 10

img_count = 0


class DigitBucket:
    def __init__(self, n: int) -> None:
        # for storing n elements at most, where n is specified in RadixInfo
        self.elements: list[int] = [0] * n
        # the actual number of elements stored
        self.count: int = 0


class RadixInfo:
    def __init__(self, n: int) -> None:
        self.arr: list[DigitBucket] = [DigitBucket(n) for _ in range(DEFAULT_RADIX)]
        # for sorting n elements
        self.n: int = n


def create_radix_info(n: int) -> RadixInfo:
    return RadixInfo(n)


def release_radix_info(radix_info: RadixInfo) -> None:
    # Nothing to do in Python: memory is reclaimed by the garbage collector.
    pass


def print_array(ptr: list[int], n: int) -> None:
    for i in range(n):
        print(f"{ptr[i]}", end="")
        if i < n - 1:
            print(", ", end="")
        else:
            print(" ", end="")
    print()


def get_max_value(ptr: list[int], n: int) -> int:
    max_val = ptr[0]

    for i in range(n):
        assert ptr[i] >= 0
        if ptr[i] > max_val:
            max_val = ptr[i]
    return max_val


def radix_sort(ptr: list[int], n: int) -> None:
    global img_count
    max_val = get_max_value(ptr, n)

    radix_info = create_radix_info(n)

    exp = 1

    while (max_val // exp) > 0:
        for i in range(n):
            r = (ptr[i] // exp) % DEFAULT_RADIX
            count = radix_info.arr[r].count
            radix_info.arr[r].elements[count] = ptr[i]
            radix_info.arr[r].count += 1

        k = 0
        for r in range(DEFAULT_RADIX):
            for j in range(radix_info.arr[r].count):
                ptr[k] = radix_info.arr[r].elements[j]
                k += 1

        array_gen_one_image(SORT_ALG_NAME, "images/" + SORT_ALG_NAME, img_count, radix_info)
        img_count += 1

        print_array(ptr, n)

        # reset the counters
        for r in range(DEFAULT_RADIX):
            radix_info.arr[r].count = 0

        exp *= DEFAULT_RADIX
    release_radix_info(radix_info)


def test_radix_sort() -> None:
    arr = [22, 45, 308, 90, 9024, 24, 2, 64, 17, 20, 0]
    # calculate the number of elements
    length = len(arr)

    print("Before sorting:")
    print_array(arr, length)

    radix_sort(arr, length)

    print("After sorting:")
    print_array(arr, length)
