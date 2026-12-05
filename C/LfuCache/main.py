from lfu_cache import (create_lfu_cache, lfu_cache_get, lfu_cache_put,
                       print_lfu_cache, release_lfu_cache)


def main() -> int:
    n = 4
    # put()
    cache = create_lfu_cache(n)
    for i in range(1, n + 1):
        lfu_cache_put(cache, i, i * 10)
        info = f"put({i}, {i * 10})"
        print_lfu_cache(cache, info)
    # get(), repeat twice
    value = 0
    for repeat in range(1, 2):
        for i in range(1, n + 1):
            found, value = lfu_cache_get(cache, i)
            info = f"get({i})"
            print_lfu_cache(cache, info)
            if found:
                print(f"<{i}, {value}>")
    # put new keys
    for i in range(n + 1, 2 * n + 1):
        lfu_cache_put(cache, i, i * 10)
        info = f"put({i}, {i * 10})"
        print_lfu_cache(cache, info)
    release_lfu_cache(cache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
