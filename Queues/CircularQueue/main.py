"""Python port of src/main.c (Circular Queue)."""
import os

from circular_queue import (create_queue, print_queue, queue_dequeue, queue_enqueue, queue_gen_one_image,
                   queue_is_empty, queue_peek, release_queue)

NUM_OF_ITERATIONS = 3


def main() -> None:
    length = 7
    p_queue = create_queue()
    iteration_cnt = 0
    img_count = 0

    # create a sub-directory 'images' (if it is not present) in the current directory
    os.system("mkdir -p images")
    # remove the *.dot and *.png files in the directory 'images'
    os.system("rm -f images/*.dot images/*.png")

    queue_gen_one_image(p_queue, "CircularQueue", "images/CircularQueue", img_count)
    img_count += 1

    while iteration_cnt < NUM_OF_ITERATIONS:
        # length *= 2
        print(f"\n\n******************** count == {iteration_cnt} *********************\n")
        for i in range(1, length + 1):
            item = i * 10
            print(f"\nQueueEnqueue(pQueue, {item})")
            queue_enqueue(p_queue, item)
            print_queue(p_queue)
            queue_gen_one_image(p_queue, "CircularQueue", "images/CircularQueue", img_count)
            img_count += 1
        print(f"\nQueuePeek(pQueue): {queue_peek(p_queue)}\n")
        print_queue(p_queue)

        while not queue_is_empty(p_queue):
            item = queue_dequeue(p_queue)
            print(f"\nQueueDequeue(pQueue) returns {item}")
            print_queue(p_queue)
            queue_gen_one_image(p_queue, "CircularQueue", "images/CircularQueue", img_count)
            img_count += 1
        iteration_cnt += 1
    release_queue(p_queue)


if __name__ == "__main__":
    main()
