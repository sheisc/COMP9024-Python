"""Queue (based on a linked list).

Python port of src/Queue.c and src/Queue.h
(named queue_ll.py so that it does not shadow the standard library module "queue").
"""
from __future__ import annotations

from typing import Optional

# C: typedef long QUEUE_ITEM_T;
QUEUE_ITEM_T = int


class QueueNode:
    """the definition of a node in a linked list"""

    def __init__(self, item: QUEUE_ITEM_T) -> None:
        self.next: Optional[QueueNode] = None
        self.item: QUEUE_ITEM_T = item


class Queue:
    """The type definition of Queue (based on a linked list)"""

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
    # visit all nodes in the queue
    while cur is not None:
        print(f"{cur.item}", end="")
        cur = cur.next
        if cur:
            print(" --> ", end="")
    print()


def create_queue() -> Queue:
    """
    Create an empty queue.

                 ----------
    p_queue ---> head: None
                 tail: None
                 n   :  0
                 -----------
                 Queue
    """
    p_queue = Queue()
    p_queue.n = 0
    p_queue.head = None
    p_queue.tail = None
    return p_queue


def release_queue(p_queue: Queue) -> None:
    """
    Release the heap space occupied by the queue.

                 ----------            ----------         ----------         ----------
    p_queue ---> head         ------>     next      ------>  next      .....   next: None
                 tail                     item               item              item
                 n                     ----------         ----------         ----------
                 -----------
                 Queue                 QueueNode          QueueNode          QueueNode
                                        ^                  ^
                                        ^                  ^
                                        ^                  ^
                                        cur                tmp

    In Python, the garbage collector reclaims the nodes once they are unreachable;
    we unlink them one by one to mirror the C code (where free() is called on each node).
    """
    cur = p_queue.head
    while cur is not None:
        tmp = cur.next
        cur.next = None  # C: free(cur)
        cur = tmp
    p_queue.head = None
    p_queue.tail = None


def queue_enqueue(p_queue: Queue, item: QUEUE_ITEM_T) -> None:
    """
    Add one node at the tail of the queue.

                 ----------            ----------         ----------         ----------
    p_queue ---> head         ------>     next      ------>  next      .....   next: None
                 tail                     item               item              item
                 n                     ----------         ----------         ----------
                 -----------
                 Queue                 QueueNode          QueueNode          QueueNode
                                                                               ^
                                                                               ^
                                                                               ^
                                                                               p_queue.tail


                                                                 ----------
                                                 p_node ---->    next  None
                                                                 item
                                                                 ----------
                                                                 QueueNode
    """
    p_node = QueueNode(item)
    # The node referenced by p_node is inserted as the last node in the queue
    p_node.item = item
    p_node.next = None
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


def queue_dequeue(p_queue: Queue) -> QUEUE_ITEM_T:
    """
    Remove the first node from the queue.

                 ----------            ----------         ----------         ----------
    p_queue ---> head         ------>     next      ------>  next      .....   next: None
                 tail                     item               item              item
                 n                     ----------         ----------         ----------
                 -----------
                 Queue                 QueueNode          QueueNode          QueueNode
                                        ^                                        ^
                                        ^                                        ^
                                        ^                                        ^
                                        ^                                       p_queue.tail
                                        p_node
    """
    assert not queue_is_empty(p_queue)
    # let p_node refer to the first node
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
    # save the data in a local variable (in C: before calling free(pNode))
    item = p_node.item
    return item


def queue_is_empty(p_queue: Queue) -> bool:
    return p_queue.n == 0


def queue_peek(p_queue: Queue) -> QUEUE_ITEM_T:
    assert not queue_is_empty(p_queue)
    assert p_queue.head is not None
    item = p_queue.head.item
    return item
