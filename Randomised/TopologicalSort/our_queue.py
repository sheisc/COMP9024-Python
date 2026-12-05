"""
Python port of src/Queue.c / src/Queue.h  (a queue based on a linked list)

Named our_queue.py so that it does not shadow the standard library module "queue".
"""
from typing import Optional


class QueueNode:
    """the definition of a node in a linked list"""

    def __init__(self, item: int) -> None:
        self.next: Optional["QueueNode"] = None
        self.item = item


class Queue:
    """The type definition of Queue (based on a linked list)"""

    def __init__(self) -> None:
        # (1) refer to the first node in the queue (2) None when the queue is empty
        self.head: Optional[QueueNode] = None
        # (1) refer to the last node in the queue  (2) None when the queue is empty
        self.tail: Optional[QueueNode] = None
        # number of elements in the queue
        self.n: int = 0


def print_queue(p_queue: Queue) -> None:
    cur = p_queue.head
    print("Queue: ", end="")
    while cur is not None:
        print("%d" % cur.item, end="")
        cur = cur.next
        if cur:
            print(" --> ", end="")
    print()


def create_queue() -> Queue:
    """
    Create an empty queue.

                ----------
  pQueue -----> head: None
                tail: None
                n   :  0
                -----------
                  Queue
    """
    return Queue()


def release_queue(p_queue: Queue) -> None:
    """
    Release the queue (the garbage collector frees the nodes; we just unlink them).

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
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


def queue_enqueue(p_queue: Queue, item: int) -> None:
    """
    Add one node at the tail of the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                                                              ^
                                                                              pQueue.tail

                                                                ----------
                                                pNode ---->     next  None
                                                                item
                                                                ----------
                                                                QueueNode
    """
    # The node referred to by p_node is inserted as the last node in the queue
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


def queue_dequeue(p_queue: Queue) -> int:
    """
    Remove the first node from the queue.

                ----------            ----------         ----------         ----------
  pQueue -----> head         ------>     next      ------>  next      .....   next: None
                tail                     item               item              item
                n                     ----------         ----------         ----------
                -----------
                  Queue               QueueNode           QueueNode           QueueNode
                                       ^                                        ^
                                       pNode                                   pQueue.tail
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


def queue_peek(p_queue: Queue) -> int:
    assert not queue_is_empty(p_queue)
    return p_queue.head.item
