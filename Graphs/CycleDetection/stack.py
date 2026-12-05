"""
    A stack based on a linked list (Python port of src/Stack.c / src/Stack.h).
"""
from __future__ import annotations

STACK_ITEM_T = int


# the definition of a node in a linked list
class StackNode:
    def __init__(self, item: STACK_ITEM_T, next: StackNode | None) -> None:
        self.next = next
        self.item = item


# The type definition of our Stack (based on a linked list)
class Stack:
    def __init__(self) -> None:
        # the top element on stack;
        # i.e., the first element in the linked list
        self.top: StackNode | None = None
        # number of elements on stack
        self.n = 0


# Test whether the stack is empty
def stack_is_empty(stack: Stack) -> bool:
    return stack.n == 0


# Create a stack
def create_stack() -> Stack:
    # empty stack
    return Stack()


"""
    Release the heap space

                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: NULL
                n                       item               item              item
                ----------            ----------         ----------         ----------
               struct Stack           StackNode          StackNode           StackNode
                                        ^                 ^
                                        ^                 ^
                                        ^                 ^
                                        cur               tmp
 """


def release_stack(stack: Stack) -> None:
    # In Python, the garbage collector frees the nodes; we just unlink them as the C code does.
    cur = stack.top
    while cur is not None:
        tmp = cur.next
        cur.next = None
        cur = tmp
    stack.top = None
    stack.n = 0


"""
    Push an item onto/at the top of the stack.

                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: NULL
                n                       item               item              item
                ----------            ----------         ----------         ----------
               struct Stack           StackNode          StackNode           StackNode


                         ----------
          pNode ---->     next
                          item
                         ----------
                        StackNode

 """


def stack_push(stack: Stack, item: STACK_ITEM_T) -> None:
    # save the item in the StackNode and
    # let the new node be the first node in the linked list
    node = StackNode(item, stack.top)
    stack.top = node
    # increase the number of elements by 1
    stack.n += 1


"""
   Pop the top item from the stack.

   (1)  Before popping
                ----------            ----------         ----------         ----------
  pStack -----> top         ------>     next      ------>  next      .....   next: NULL
                n                       item               item              item
                ----------            ----------         ----------         ----------
               struct Stack           StackNode          StackNode           StackNode
                                       ^
                                       ^
                                       ^
                                StackNode *top

   (2)  After popping
                ----------                               ----------          ----------
  pStack ----->   top        ----------------------->     next        .....   next: NULL
                   n                                      item                item
                ----------                               ----------          ----------
               struct Stack                              StackNode            StackNode
                                    ----------
                                     next
                                     item
                                    ----------
                                    StackNode
                                       ^
                                       ^
                                       ^
                                StackNode *top
 """


def stack_pop(stack: Stack) -> STACK_ITEM_T:
    assert not stack_is_empty(stack)
    # let 'top' point to the first node in the linked list
    top = stack.top
    assert top is not None
    # remove the first node from the linked list
    stack.top = top.next
    # decrease the number of elements by 1
    stack.n -= 1
    return top.item


# Peek the top item without popping
def stack_peek(stack: Stack) -> STACK_ITEM_T:
    assert not stack_is_empty(stack)
    assert stack.top is not None
    return stack.top.item


def print_stack(stack: Stack) -> None:
    cur = stack.top
    print("Stack: ", end="")
    while cur is not None:
        print(f"{cur.item}", end="")
        cur = cur.next
        if cur:
            print(" ", end="")
    print()


#/***********************  Iterator interface for a stack ******************/
class StackIterator:
    def __init__(self, stack_element: StackNode | None) -> None:
        self.stack_element = stack_element


def get_iterator(stack: Stack) -> StackIterator:
    return StackIterator(stack.top)


def has_next(it: StackIterator) -> bool:
    return it.stack_element is not None


def next_item(it: StackIterator) -> STACK_ITEM_T:
    cur = it.stack_element
    assert cur is not None
    item = cur.item
    it.stack_element = cur.next
    return item


def test_iterator() -> None:
    # Create a stack
    stack = create_stack()
    # Push 20, 24, 90 in turn
    stack_push(stack, 20)
    stack_push(stack, 24)
    stack_push(stack, 90)
    # Get an iterator of the stack
    it = get_iterator(stack)
    # visit each element of the stack: 90, 24, 20
    while has_next(it):
        item = next_item(it)
        print(f"NextItem(it) = {item}")
    # All the elements are still on the stack
    print_stack(stack)
    # Release the heap space
    release_stack(stack)
