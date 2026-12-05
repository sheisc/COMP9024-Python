"""Python port of src/main.c (Queue based on a linked list)."""
from queue_ll import (create_queue, print_queue, queue_dequeue, queue_enqueue, queue_is_empty,
                      queue_peek, release_queue)


def main() -> None:
    arr = [30, 20, 50, 60, 70]
    length = len(arr)
    p_queue = create_queue()

    for i in range(length):
        print(f"\nQueueEnqueue(pQueue, {arr[i]})")
        queue_enqueue(p_queue, arr[i])
        print_queue(p_queue)
    print(f"\nQueuePeek(pQueue): {queue_peek(p_queue)}\n")
    print_queue(p_queue)

    while not queue_is_empty(p_queue):
        item = queue_dequeue(p_queue)
        print(f"\nQueueDequeue(pQueue) returns {item}")
        print_queue(p_queue)
    release_queue(p_queue)


if __name__ == "__main__":
    main()
