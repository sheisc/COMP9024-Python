"""
Python port of src/Stack.c / src/Stack.h  (a stack based on a linked list)

The items are PositionInfo objects (STACK_ITEM_T is struct PositionInfo * in C).
"""
from typing import Any, Optional


class StackNode:
    """the definition of a node in a linked list"""

    def __init__(self, item: Any, next: Optional["StackNode"] = None) -> None:
        self.next = next
        self.item = item


class Stack:
    """The type definition of our Stack (based on a linked list)"""

    def __init__(self) -> None:
        # the top element on stack;
        # i.e., the first element in the linked list
        self.top: Optional[StackNode] = None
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
  pStack -----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                 Stack                StackNode          StackNode           StackNode
                                        ^                 ^
                                        cur               tmp

    In Python the garbage collector frees the nodes; we just unlink them
    (mirroring the loop over the list in the C version).
    """
    cur = p_stack.top
    while cur is not None:
        tmp = cur.next
        cur.next = None      # free(cur)
        cur = tmp
    p_stack.top = None
    p_stack.n = 0


def stack_push(p_stack: Stack, item: Any) -> None:
    """
    Push an item onto/at the top of the stack.

                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                 Stack                StackNode          StackNode           StackNode

                         ----------
          pNode ---->     next
                          item
                         ----------
                        StackNode
    """
    # save the item in the StackNode
    p_node = StackNode(item)
    # Let the node referred to by p_node be the first node in the linked list
    p_node.next = p_stack.top
    p_stack.top = p_node
    # increase the number of elements by 1
    p_stack.n += 1


def stack_pop(p_stack: Stack) -> Any:
    """
   Pop the top item from the stack.

   (1)  Before popping
                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                 Stack                StackNode          StackNode           StackNode
                                       ^
                                      top

   (2)  After popping
                ----------                               ----------          ----------
  pStack ----->   top        ----------------------->     next        .....   next: None
                   n                                      item                item
                ----------                               ----------          ----------
                 Stack                                   StackNode            StackNode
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
    # the node becomes garbage once 'top' goes out of scope
    return top.item


# Peek the top item without popping
def stack_peek(p_stack: Stack) -> Any:
    assert not stack_is_empty(p_stack)
    return p_stack.top.item
