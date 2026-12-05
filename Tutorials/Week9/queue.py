"""A queue based on a singly linked list (Python port of src/Queue.c / Queue.h).

QUEUE_ITEM_T is BiTreeNodePtr in the C code; here the queue simply holds any object.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

# typedef BiTreeNodePtr QUEUE_ITEM_T;
QUEUE_ITEM_T = Any


# the definition of a node in a linked list
@dataclass
class QueueNode:
    next: QueueNode | None
    item: QUEUE_ITEM_T


# The type definition of Queue (based on a linked list)
class Queue:
    def __init__(self) -> None:
        # (1) refer to the first node in the queue (2) None when the queue is empty
        self.head: QueueNode | None = None
        # (1) refer to the last node in the queue  (2) None when the queue is empty
        self.tail: QueueNode | None = None
        # number of elements in the queue
        self.n: int = 0


# for debugging (C prints the pointer values with %p; we use id() as a stand-in)
def print_queue(p_queue: Queue) -> None:
    cur = p_queue.head
    print("Queue: ", end="")
    while cur is not None:
        print(hex(id(cur.item)), end="")
        cur = cur.next
        if cur:
            print(" --> ", end="")
    print()


def create_queue() -> Queue:
    """
    Create an empty queue.

                ----------
  p_queue ----> head: None
                tail: None
                n   :  0
                -----------
                  Queue
    """
    return Queue()


def release_queue(p_queue: Queue) -> None:
    """
    Release the space occupied by the queue.

                ----------            ----------         ----------         ----------
  p_queue ----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                       ^                  ^
                                       cur                tmp

    (In Python, unlinking the nodes is enough; the garbage collector frees them.)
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
  p_queue ----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                                                              ^
                                                                              p_queue.tail

                                                                ----------
                                                p_node ---->    next  None
                                                                item
                                                                ----------
                                                                QueueNode
    """
    # The node referred to by p_node is inserted as the last node in the queue
    p_node = QueueNode(next=None, item=item)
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
  p_queue ----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                       ^                                        ^
                                       p_node                                  p_queue.tail
    """
    assert not queue_is_empty(p_queue)
    # let p_node refer to the first node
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
