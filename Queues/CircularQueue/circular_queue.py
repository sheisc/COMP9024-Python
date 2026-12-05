"""Circular Queue (based on an array).

Python port of src/Queue.c and src/Queue.h
(named circular_queue.py so that it does not shadow the standard library module "queue").

The C version manages a dynamically allocated array (malloc/memcpy/free).
Here a fixed-length Python list plays the role of that array; when the queue is full
a new, twice-as-long list is created and the items are copied over (like ResizeQueue() in C).
"""
import os

# C: typedef long QUEUE_ITEM_T;
QUEUE_ITEM_T = int

# number of items, not in bytes, INITIAL_QUEUE_SIZE  >= 2
INITIAL_QUEUE_SIZE = 2

# C: sizeof(QUEUE_ITEM_T), used to emulate the addresses pItems + i in the dot files
_SIZEOF_QUEUE_ITEM_T = 8


class Queue:
    """The type definition of Circular Queue (based on an array)"""

    def __init__(self) -> None:
        # The index of the first element in the queue
        self.head: int = 0
        # The index of the next available slot
        self.tail: int = 0
        # The current capacity of the queue.
        # At most (size - 1) elements are used for simplifying queue_enqueue(), queue_is_full(), queue_is_empty(), ...
        self.size: int = 0
        # An array dynamically allocated on heap (a fixed-length list here)
        self.p_items: list[QUEUE_ITEM_T] = []


def next_position(p_queue: Queue, cur: int) -> int:
    """Get the next position in the circular queue"""
    next_pos = (cur + 1) % p_queue.size
    return next_pos


def queue_is_full(p_queue: Queue) -> bool:
    """Only (size - 1) slots are used"""
    return p_queue.head == next_position(p_queue, p_queue.tail)
    # return p_queue.head == (p_queue.tail + 1) % p_queue.size


def queue_is_empty(p_queue: Queue) -> bool:
    return p_queue.head == p_queue.tail


def print_queue(p_queue: Queue) -> None:
    cur = p_queue.head
    print(f"Queue(head = {p_queue.head}, tail = {p_queue.tail}, size = {p_queue.size}, "
          f"len = {queue_length(p_queue)}): ", end="")
    while cur != p_queue.tail:
        print(f"{p_queue.p_items[cur]} ", end="")
        cur = next_position(p_queue, cur)
    print()


def create_queue() -> Queue:
    """
    Create an empty queue.

                  ----------                   ----------------
    p_queue ----> head                          p_items[size-1]
                  tail
                  n                               ...
                  size                          p_items[1]
                  p_items     --------------->  p_items[0]
                  -----------                  ----------------
                  Queue                         Array on the heap
    """
    p_queue = Queue()
    p_items = [0] * INITIAL_QUEUE_SIZE
    assert INITIAL_QUEUE_SIZE >= 2

    p_queue.head = 0
    p_queue.tail = 0
    p_queue.size = INITIAL_QUEUE_SIZE
    p_queue.p_items = p_items
    return p_queue


def resize_queue(p_queue: Queue) -> None:
    """This function is used to increase the capacity of the queue when it is full."""
    assert queue_is_full(p_queue)
    # print("\t\t\t\t\t\t\t\t ................ ResizeQueue() ...............")

    new_size = p_queue.size * 2
    p_new_items = [0] * new_size

    head = p_queue.head
    tail = p_queue.tail
    if tail > head:
        """
        Items in the queue:
                                                                     (Not Used)
            p_items[0] p_items[1] p_items[2]  ...   p_items[size - 2]  p_items[size - 1]
             ^                                                          ^
             ^                                                          ^
             |                                                          |
             head==0                                                     tail==size -1
        """
        n = tail - head
        # C: memcpy(pNewItems + head, pQueue->pItems + head, n * sizeof(QUEUE_ITEM_T));
        p_new_items[head:head + n] = p_queue.p_items[head:head + n]
    else:
        assert tail < head
        """
        Items in the queue:
                          (Not Used)
            p_items[0] ...  p_items[i] ...  p_items[k]  ...   p_items[size - 2]  p_items[size - 1]
                             ^               ^
                             ^               ^
                             |               |
                            tail==i          head==k

                                             | .............  n2  ....................|
            |... n1  ...|

            There are n2 elements from p_items[head] to p_items[size-1].

            There are n1 elements from p_items[0] to p_items[tail - 1].
        """
        n2 = p_queue.size - head
        n1 = tail - 0
        p_new_items[head:head + n2] = p_queue.p_items[head:head + n2]
        # n1 might be 0 when tail is 0
        if n1 > 0:
            p_new_items[head + n2:head + n2 + n1] = p_queue.p_items[0:n1]
        # adjust the position of tail
        p_queue.tail = head + n1 + n2
    p_queue.size = new_size
    p_queue.p_items = p_new_items


def release_queue(p_queue: Queue) -> None:
    """
    Release the heap space occupied by the queue.
    (Nothing to do in Python: the garbage collector reclaims it.)
    """
    pass


def queue_enqueue(p_queue: Queue, item: QUEUE_ITEM_T) -> None:
    if queue_is_full(p_queue):
        resize_queue(p_queue)

    p_queue.p_items[p_queue.tail] = item
    # let tail point to the next available slot
    p_queue.tail = next_position(p_queue, p_queue.tail)


def queue_dequeue(p_queue: Queue) -> QUEUE_ITEM_T:
    assert not queue_is_empty(p_queue)

    # Get the first element
    item = p_queue.p_items[p_queue.head]
    # Its successor now becomes the new first element
    p_queue.head = next_position(p_queue, p_queue.head)

    return item


def queue_peek(p_queue: Queue) -> QUEUE_ITEM_T:
    assert not queue_is_empty(p_queue)
    item = p_queue.p_items[p_queue.head]
    return item


def queue_length(p_queue: Queue) -> int:
    """Get the number of elements in the queue"""
    if p_queue.tail >= p_queue.head:
        n = p_queue.tail - p_queue.head
    else:
        n = p_queue.tail + p_queue.size - p_queue.head
    return n


########################## Queue2Dot (for visualizing the algorithm) ##########################

def is_legal_index(p_queue: Queue, i: int) -> bool:
    head = p_queue.head
    tail = p_queue.tail
    if not queue_is_empty(p_queue):
        if tail > head:
            return head <= i < tail
        else:  # tail < head
            return (head <= i <= p_queue.size - 1) or (0 <= i < tail)
    else:
        return False


def _addr(p_queue: Queue, i: int) -> str:
    """
    Emulate the C address (pQueue->pItems + i): id() of the list stands in for the
    base address of the heap array.
    """
    return hex(id(p_queue.p_items) + i * _SIZEOF_QUEUE_ITEM_T)


def _pseudo_addr(neg: int) -> str:
    """C: (QUEUE_ITEM_T *) (-8) printed with %p on a 64-bit machine"""
    return hex(neg & 0xFFFFFFFFFFFFFFFF)


def queue2dot(p_queue: Queue, file_path: str, graph_name: str, display_visited: int) -> None:
    """
    Dot Files
    """
    # FIXME:  check sanity of the parameters.
    with open(file_path, "w") as dot_file:
        dot_file.write(f"digraph {graph_name} {{\n")
        dot_file.write("rankdir=\"LR\";\n")

        cur = 0
        pseudo_queue_node = _pseudo_addr(-8)
        dot_file.write(f"\"{pseudo_queue_node}\" [label=\"size={p_queue.size}, n={queue_length(p_queue)}\"]  \n")

        dot_file.write(f"\"{pseudo_queue_node}\" -> \"{_addr(p_queue, cur)}\" [style=invis] \n")

        while cur < p_queue.size:
            # test whether there is a successor
            if cur + 1 < p_queue.size:
                dot_file.write(f"\"{_addr(p_queue, cur)}\" -> \"{_addr(p_queue, cur + 1)}\" \n")
            # draw the current node
            if is_legal_index(p_queue, cur):
                dot_file.write(f"\"{_addr(p_queue, cur)}\" [label=\"{p_queue.p_items[cur]}\"] [shape=box] \n")
            else:
                dot_file.write(f"\"{_addr(p_queue, cur)}\" [label=\" \"] [color=grey] [shape=box] [style=filled] \n")
            # draw the head index
            if cur == p_queue.head:
                pseudo_head_node = _pseudo_addr(-16)
                dot_file.write(f"\"{pseudo_head_node}\" -> {{\"{_addr(p_queue, cur)}\"}}  [color=orange]\n")
                dot_file.write(f"\"{pseudo_head_node}\" [label=\"head={cur}\"] [shape=hexagon]\n")
            # draw the tail index
            if cur == p_queue.tail:
                pseudo_tail_node = _pseudo_addr(-24)
                dot_file.write(f"\"{pseudo_tail_node}\" -> {{\"{_addr(p_queue, cur)}\"}}  [color=blue]\n")
                dot_file.write(f"\"{pseudo_tail_node}\" [label=\"tail={cur}\"] [shape=hexagon]\n")
            cur += 1
        dot_file.write("}\n")


def queue_gen_one_image(p_queue: Queue, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    queue2dot(p_queue, dot_file_name, graph_name, 1)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"

    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
