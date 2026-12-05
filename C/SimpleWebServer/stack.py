"""
    A stack based on a linked list (port of src/Stack.c).

    In the web server, STACK_ITEM_T is pthread_t (a thread ID); in Python we store the
    threading.Thread objects themselves so that they can be joined.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

STACK_ITEM_T = Any


# the definition of a node in a linked list
@dataclass
class StackNode:
    next: Optional[StackNode]
    item: STACK_ITEM_T


# The type definition of our Stack (based on a linked list)
class Stack:
    def __init__(self) -> None:
        # the top element on stack; i.e., the first element in the linked list
        self.top: Optional[StackNode] = None
        # number of elements on stack
        self.n = 0


# Test whether the stack is empty
def stack_is_empty(p_stack: Stack) -> bool:
    return p_stack.n == 0


# Create a stack
def create_stack() -> Stack:
    return Stack()


def release_stack(p_stack: Stack) -> None:
    """
        Release the nodes (C: free() each node; Python: unlink them, the GC frees memory)

                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                  Stack               StackNode          StackNode           StackNode
                                        ^                 ^
                                        cur               tmp
    """
    cur = p_stack.top
    while cur is not None:
        tmp = cur.next
        cur.next = None
        cur = tmp
    p_stack.top = None
    p_stack.n = 0


def stack_push(p_stack: Stack, item: STACK_ITEM_T) -> None:
    """
        Push an item onto/at the top of the stack.

                ----------            ----------         ----------
  pStack -----> top         ------>     next      .....   next: None
                n                       item              item
                ----------            ----------         ----------

                         ----------
          pNode ---->     next
                          item
                         ----------
    """
    # save the item in the StackNode and
    # let the node be the first node in the linked list
    p_node = StackNode(next=p_stack.top, item=item)
    p_stack.top = p_node
    # increase the number of elements by 1
    p_stack.n += 1


def stack_pop(p_stack: Stack) -> STACK_ITEM_T:
    """
        Pop the top item from the stack.

   (1)  Before popping
                ----------            ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....
                n                       item               item
                ----------            ----------         ----------
                                       ^
                                      top
   (2)  After popping
                ----------                               ----------
  pStack ----->   top        ----------------------->     next        .....
                   n                                      item
                ----------                               ----------
    """
    assert not stack_is_empty(p_stack)
    # let 'top' point to the first node in the linked list
    top = p_stack.top
    # remove the first node from the linked list
    p_stack.top = top.next
    # decrease the number of elements by 1
    p_stack.n -= 1
    return top.item


# Peek the top item without popping
def stack_peek(p_stack: Stack) -> STACK_ITEM_T:
    assert not stack_is_empty(p_stack)
    return p_stack.top.item
