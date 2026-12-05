"""
    A queue based on a linked list (Python port of src/Queue.c / src/Queue.h).
"""
from __future__ import annotations

QUEUE_ITEM_T = int


# the definition of a node in a linked list
class QueueNode:
    def __init__(self, item: QUEUE_ITEM_T) -> None:
        self.next: QueueNode | None = None
        self.item = item


# The type definition of Queue (based on a linked list)
class Queue:
    def __init__(self) -> None:
        # (1) point to the first node in the queue (2) None when the queue is empty
        self.head: QueueNode | None = None
        # (1) point to the last node in the queue  (2) None when the queue is empty
        self.tail: QueueNode | None = None
        # number of elements in the queue
        self.n = 0


def print_queue(queue: Queue) -> None:
    cur = queue.head
    print("Queue: ", end="")
    while cur is not None:
        print(f"{cur.item}", end="")
        cur = cur.next
        if cur:
            print(" --> ", end="")
    print()


"""
    Create an empty queue.

                ----------
  pQueue -----> head: NULL
                tail: NULL
                n   :  0
                -----------
               struct Queue

 """


def create_queue() -> Queue:
    return Queue()


"""
    Release the heap space occupied by the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: NULL
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
               struct Queue           QueueNode           QueueNode           QueueNode
                                       ^                  ^
                                       ^                  ^
                                       ^                  ^
                                       cur                tmp

 """


def release_queue(queue: Queue) -> None:
    # Python's garbage collector frees the nodes; we unlink them as the C code frees them.
    cur = queue.head
    while cur is not None:
        tmp = cur.next
        cur.next = None
        cur = tmp
    queue.head = queue.tail = None
    queue.n = 0


"""
    Add one node at the tail of the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: NULL
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
               struct Queue           QueueNode           QueueNode           QueueNode
                                                                              ^
                                                                              ^
                                                                              ^
                                                                              pQueue->tail


                                                                ----------
                                                pNode ---->     next  NULL
                                                                item
                                                                ----------
                                                                QueueNode

 """


def queue_enqueue(queue: Queue, item: QUEUE_ITEM_T) -> None:
    # The new node is inserted as the last node in the queue
    node = QueueNode(item)
    # Test whether the queue is empty
    if queue_is_empty(queue):
        queue.head = node
        queue.tail = node
    else:
        assert queue.tail is not None
        queue.tail.next = node
        queue.tail = node
    # increase the number of nodes by 1
    queue.n += 1


"""
    Remove the first node from the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: NULL
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
               struct Queue           QueueNode           QueueNode           QueueNode
                                       ^                                        ^
                                       ^                                        ^
                                       ^                                        ^
                                       ^                                       pQueue->tail
                                       pNode

 """


def queue_dequeue(queue: Queue) -> QUEUE_ITEM_T:
    assert not queue_is_empty(queue)
    # let node point to the first node
    node = queue.head
    assert node is not None
    # remove the first node from the queue
    queue.head = node.next
    # If the queue becomes empty after queue_dequeue(),
    # we also need to set queue.tail to be None
    if queue.head is None:
        queue.tail = None
    # decrease the number of nodes by 1
    queue.n -= 1
    return node.item


def queue_is_empty(queue: Queue) -> bool:
    return queue.n == 0


def queue_peek(queue: Queue) -> QUEUE_ITEM_T:
    assert not queue_is_empty(queue)
    assert queue.head is not None
    return queue.head.item
