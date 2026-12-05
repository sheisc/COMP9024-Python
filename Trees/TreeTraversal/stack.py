"""
    A stack based on a linked list (Python port of Stack.c).

                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: None
                n                       item               item              item
                ----------            ----------         ----------         ----------
                 Stack                StackNode          StackNode           StackNode

    In C, StackNode objects are allocated with malloc() and released with free().
    In Python, the garbage collector reclaims nodes that are no longer referenced.
"""
from __future__ import annotations
from typing import Any, Optional


class StackNode:
    def __init__(self, item: Any, next_: Optional["StackNode"]) -> None:
        self.next = next_
        self.item = item


class Stack:
    def __init__(self) -> None:
        # the top element on stack; i.e., the first element in the linked list
        self.top: Optional[StackNode] = None
        # number of elements on stack
        self.n = 0


# Create a stack
def create_stack() -> Stack:
    return Stack()


# Release the stack (nothing to do in Python, kept for mapping to the C code)
def release_stack(p_stack: Stack) -> None:
    p_stack.top = None
    p_stack.n = 0


# Test whether the stack is empty
def stack_is_empty(p_stack: Stack) -> bool:
    return p_stack.n == 0


# Push an item onto/at the top of the stack.
def stack_push(p_stack: Stack, item: Any) -> None:
    # Let the new node be the first node in the linked list
    p_stack.top = StackNode(item, p_stack.top)
    # increase the number of elements by 1
    p_stack.n += 1


# Pop the top item from the stack.
def stack_pop(p_stack: Stack) -> Any:
    assert not stack_is_empty(p_stack)
    top = p_stack.top
    # remove the first node from the linked list
    p_stack.top = top.next
    # decrease the number of elements by 1
    p_stack.n -= 1
    return top.item


# Peek the top item without popping
def stack_peek(p_stack: Stack) -> Any:
    assert not stack_is_empty(p_stack)
    return p_stack.top.item
