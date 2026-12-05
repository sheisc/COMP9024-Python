"""
A queue based on a singly linked list (Python port of Queue.c / Queue.h).

The module is named queue_adt.py (not queue.py) so that it does not shadow
Python's standard 'queue' module.
"""
from __future__ import annotations

from typing import Optional

# typedef long QUEUE_ITEM_T;
QueueItemTy = int


# the definition of a node in a linked list
class QueueNode:
    def __init__(self, item: QueueItemTy) -> None:
        self.next: Optional[QueueNode] = None
        self.item: QueueItemTy = item


# The type definition of Queue (based on a linked list)
class Queue:
    def __init__(self) -> None:
        # (1) point to the first node in the queue (2) None when the queue is empty
        self.head: Optional[QueueNode] = None
        # (1) point to the last node in the queue  (2) None when the queue is empty
        self.tail: Optional[QueueNode] = None
        # number of elements in the queue
        self.n: int = 0


def print_queue(p_queue: Queue) -> None:
    cur = p_queue.head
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
  pQueue -----> head: None
                tail: None
                n   :  0
                -----------
                  Queue
"""
def create_queue() -> Queue:
    return Queue()


"""
    Release the queue.

    In C, every QueueNode had to be free()-ed explicitly.
    In Python, the garbage collector reclaims the nodes once they are unreachable,
    so we only need to drop the references.
"""
def release_queue(p_queue: Queue) -> None:
    p_queue.head = None
    p_queue.tail = None
    p_queue.n = 0


"""
    Add one node at the tail of the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                                                              ^
                                                                              ^
                                                                              pQueue.tail

                                                                ----------
                                                pNode ---->     next  None
                                                                item
                                                                ----------
                                                                QueueNode
"""
def queue_enqueue(p_queue: Queue, item: QueueItemTy) -> None:
    # The node pointed to by p_node is inserted as the last node in the queue
    p_node = QueueNode(item)
    # Test whether the queue is empty
    if queue_is_empty(p_queue):
        p_queue.head = p_node
        p_queue.tail = p_node
    else:
        assert p_queue.tail is not None
        p_queue.tail.next = p_node
        p_queue.tail = p_node
    # increase the number of nodes by 1
    p_queue.n += 1


"""
    Remove the first node from the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                       ^                                        ^
                                       ^                                       pQueue.tail
                                       pNode
"""
def queue_dequeue(p_queue: Queue) -> QueueItemTy:
    assert not queue_is_empty(p_queue)
    # let p_node point to the first node
    p_node = p_queue.head
    assert p_node is not None
    # remove the first node from the queue
    p_queue.head = p_node.next
    # If the queue becomes empty after queue_dequeue(),
    # we also need to set p_queue.tail to be None
    if p_queue.head is None:
        p_queue.tail = None
    # decrease the number of nodes by 1
    p_queue.n -= 1
    return p_node.item


def queue_is_empty(p_queue: Queue) -> bool:
    return p_queue.n == 0


def queue_peek(p_queue: Queue) -> QueueItemTy:
    assert not queue_is_empty(p_queue)
    assert p_queue.head is not None
    return p_queue.head.item
