"""
    A queue based on a linked list (Python port of Queue.c).

    (Named queue_.py to avoid shadowing Python's standard 'queue' module.)

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
"""
from __future__ import annotations
from typing import Any, Optional


class QueueNode:
    def __init__(self, item: Any) -> None:
        self.next: Optional["QueueNode"] = None
        self.item = item


class Queue:
    def __init__(self) -> None:
        # (1) point to the first node in the queue (2) None when the queue is empty
        self.head: Optional[QueueNode] = None
        # (1) point to the last node in the queue  (2) None when the queue is empty
        self.tail: Optional[QueueNode] = None
        # number of elements in the queue
        self.n = 0


def print_queue(p_queue: Queue) -> None:
    cur = p_queue.head
    print("Queue: ", end="")
    while cur is not None:
        # C prints the pointer value (%p); id() is used as a stand-in
        print(hex(id(cur.item)), end="")
        cur = cur.next
        if cur:
            print(" --> ", end="")
    print()


# Create an empty queue.
def create_queue() -> Queue:
    return Queue()


# Release the queue (garbage collected in Python; kept for mapping to the C code)
def release_queue(p_queue: Queue) -> None:
    p_queue.head = p_queue.tail = None
    p_queue.n = 0


# Add one node at the tail of the queue.
def queue_enqueue(p_queue: Queue, item: Any) -> None:
    p_node = QueueNode(item)
    # Test whether the queue is empty
    if queue_is_empty(p_queue):
        p_queue.head = p_node
        p_queue.tail = p_node
    else:
        p_queue.tail.next = p_node
        p_queue.tail = p_node
    # increase the number of nodes by 1
    p_queue.n += 1


# Remove the first node from the queue.
def queue_dequeue(p_queue: Queue) -> Any:
    assert not queue_is_empty(p_queue)
    p_node = p_queue.head
    # remove the first node from the queue
    p_queue.head = p_node.next
    # If the queue becomes empty, we also need to set tail to be None
    if p_queue.head is None:
        p_queue.tail = None
    # decrease the number of nodes by 1
    p_queue.n -= 1
    return p_node.item


def queue_is_empty(p_queue: Queue) -> bool:
    return p_queue.n == 0


def queue_peek(p_queue: Queue) -> Any:
    assert not queue_is_empty(p_queue)
    return p_queue.head.item
