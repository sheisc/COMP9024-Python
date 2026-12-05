"""A stack based on a singly linked list (Python port of src/Stack.c / Stack.h).
# Used to save the node id of a graph in Week7

In C each StackNode is malloc()-ed and free()-d explicitly; in Python the nodes are
ordinary objects reclaimed by the garbage collector.
"""
from __future__ import annotations

from dataclasses import dataclass

# typedef long STACK_ITEM_T;
STACK_ITEM_T = int


# the definition of a node in a linked list
@dataclass
class StackNode:
    next: StackNode | None
    item: STACK_ITEM_T


# The type definition of our Stack (based on a linked list)
class Stack:
    def __init__(self) -> None:
        # the top element on stack;
        # i.e., the first element in the linked list
        self.top: StackNode | None = None
        # number of elements on stack
        self.n: int = 0


# Test whether the stack is empty
def stack_is_empty(p_stack: Stack) -> bool:
    return p_stack.n == 0


# Create a stack
def create_stack() -> Stack:
    # empty stack
    return Stack()


def release_stack(p_stack: Stack) -> None:
    """
    Release the heap space

                ----------            ----------         ----------         ----------
  p_stack ----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                  Stack               StackNode          StackNode           StackNode
                                        ^                 ^
                                        cur               tmp

    (In Python, unlinking the nodes is enough; the garbage collector frees them.)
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

                ----------            ----------         ----------         ----------
  p_stack ----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                  Stack               StackNode          StackNode           StackNode

                         ----------
          p_node ---->    next
                          item
                         ----------
                        StackNode
    """
    # save the item in the StackNode, and
    # let the node referred to by p_node be the first node in the linked list
    p_node = StackNode(next=p_stack.top, item=item)
    p_stack.top = p_node
    # increase the number of elements by 1
    p_stack.n += 1


def stack_pop(p_stack: Stack) -> STACK_ITEM_T:
    """
   Pop the top item from the stack.

   (1)  Before popping
                ----------            ----------         ----------         ----------
  p_stack ----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                  Stack               StackNode          StackNode           StackNode
                                       ^
                                      top

   (2)  After popping
                ----------                               ----------          ----------
  p_stack ---->   top        ----------------------->     next        .....   next: None
                   n                                      item                item
                ----------                               ----------          ----------
                  Stack                                  StackNode            StackNode
                                    ----------
                                     next
                                     item
                                    ----------
                                    StackNode
                                       ^
                                      top
    """
    assert not stack_is_empty(p_stack)
    # let 'top' refer to the first node in the linked list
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


# For debugging
def print_stack(p_stack: Stack) -> None:
    cur = p_stack.top
    print("Stack: ", end="")
    while cur is not None:
        print(f"{cur.item}", end="")
        cur = cur.next
        if cur:
            print(" --> ", end="")
    print()
