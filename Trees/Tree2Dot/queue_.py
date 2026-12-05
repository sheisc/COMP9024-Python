"""A queue based on a singly linked list. Python port of Queue.c / Queue.h.

(Named queue_.py so that it does not shadow Python's standard 'queue' module.)
"""
from __future__ import annotations

from typing import Any, Optional

# In C: typedef BiTreeNodePtr QUEUE_ITEM_T;
QUEUE_ITEM_T = Any


class QueueNode:
    """the definition of a node in a linked list"""

    def __init__(self, item: QUEUE_ITEM_T) -> None:
        self.next: Optional[QueueNode] = None
        self.item: QUEUE_ITEM_T = item


class Queue:
    """The type defintion of Queue (based on a linked list)"""

    def __init__(self) -> None:
        # (1) point to the first node in the queue (2) None when the queue is empty
        self.head: Optional[QueueNode] = None
        # (1) point to the last node in the queue  (2) None when the queue is empty
        self.tail: Optional[QueueNode] = None
        # number of elements in the queue
        self.n: int = 0


def print_queue(p_queue: Queue) -> None:
    cur = p_queue.head
    out = "Queue: "
    while cur is not None:
        out += hex(id(cur.item))  # "%p" in C
        cur = cur.next
        if cur:
            out += " --> "
    print(out)


def create_queue() -> Queue:
    """
    Create an empty queue.

                ----------
  pQueue -----> head: NULL
                tail: NULL
                n   :  0
                -----------
               struct Queue
    """
    return Queue()


def release_queue(p_queue: Queue) -> None:
    """
    Release the space occupied by the queue.
    (In C, every QueueNode is freed; in Python we just unlink them
    and let the garbage collector reclaim the memory.)

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: NULL
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
               struct Queue           QueueNode           QueueNode           QueueNode
                                       ^                  ^
                                       cur                tmp
    """
    cur = p_queue.head
    while cur is not None:
        tmp = cur.next
        cur.next = None
        cur = tmp
    p_queue.head = p_queue.tail = None
    p_queue.n = 0


def queue_enqueue(p_queue: Queue, item: QUEUE_ITEM_T) -> None:
    """
    Add one node at the tail of the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: NULL
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
               struct Queue           QueueNode           QueueNode           QueueNode
                                                                              ^
                                                                              pQueue->tail

                                                                ----------
                                                pNode ---->     next  NULL
                                                                item
                                                                ----------
                                                                QueueNode
    """
    # The node pointed to by p_node is inserted as the last node in the queue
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


def queue_dequeue(p_queue: Queue) -> QUEUE_ITEM_T:
    """
    Remove the first node from the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: NULL
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
               struct Queue           QueueNode           QueueNode           QueueNode
                                       ^                                        ^
                                       pNode                                   pQueue->tail
    """
    assert not queue_is_empty(p_queue)
    # let p_node point to the first node
    p_node = p_queue.head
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


def queue_peek(p_queue: Queue) -> QUEUE_ITEM_T:
    assert not queue_is_empty(p_queue)
    return p_queue.head.item
