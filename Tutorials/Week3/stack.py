"""An array-based stack (Python port of src/Stack.c / Stack.h).

The C version stores items in a heap array allocated with malloc().
Here a fixed-size Python list ([0] * size) emulates that heap array, so the
capacity still has to be grown explicitly when the stack is full (Q1-Q5).
"""
from __future__ import annotations

# typedef long STACK_ITEM_T;
STACK_ITEM_T = int

# number of items, not in bytes
INITIAL_STACK_SIZE = 64

# the top position when a stack is empty
TOP_POS_FOR_EMPTY_STACK = -1


# The type definition of our Stack
class Stack:
    def __init__(self) -> None:
        # the current capacity size of a stack, in the number of items, not in bytes
        self.size: int = 0
        # the stack top position
        self.top: int = TOP_POS_FOR_EMPTY_STACK
        # p_items refers to a fixed-size list (emulating an array allocated in heap)
        self.p_items: list[STACK_ITEM_T] = []


# Test whether the stack is full
def stack_is_full(p_stack: Stack) -> bool:
    return p_stack.top == p_stack.size - 1


# Test whether the stack is empty
def stack_is_empty(p_stack: Stack) -> bool:
    return p_stack.top == TOP_POS_FOR_EMPTY_STACK


# Create a stack
def create_stack() -> Stack:
    p_stack = Stack()
    # emulate malloc(sizeof(STACK_ITEM_T) * INITIAL_STACK_SIZE)
    p_items = [0] * INITIAL_STACK_SIZE

    p_stack.size = INITIAL_STACK_SIZE
    p_stack.top = TOP_POS_FOR_EMPTY_STACK
    p_stack.p_items = p_items
    return p_stack


# Release the heap space (the garbage collector does the real work in Python)
def release_stack(p_stack: Stack | None) -> None:
    if p_stack:
        p_stack.p_items = []


# Push an item onto/at the top of the stack
def stack_push(p_stack: Stack, item: STACK_ITEM_T) -> None:
    if stack_is_full(p_stack):
        # Please complete the following code in Q1-Q5.
        #
        # Q1. allocate a new, larger "array" (e.g. [0] * new_size),
        #     and save it in a variable named new_items
        #
        # Q2. copy the items in p_stack.p_items to new_items
        #     (C: memcpy(); Python: slice assignment)
        #
        # Q3. release the unused old array (C: free(); Python: drop the reference)
        # Q4. double the capacity size of the stack
        # Q5. let p_stack.p_items refer to the array allocated in Q1
        #
        # You need to echo these questions in our weekly Quiz.
        # Our tutors will NOT answer these questions in the tutorial.
        #
        # To test the code you have completed, you can set INITIAL_STACK_SIZE to be 2 (in stack.py)

        # Double the capacity of the stack

        # Q1. ___________________
        # assert new_items
        # Q2. ___________________
        # Q3. ___________________
        # Q4. ___________________
        # Q5. ___________________
        pass

    # Now the stack is not full. Let us do the push operation.
    p_stack.top += 1
    p_stack.p_items[p_stack.top] = item


# Pop the top item from the stack
def stack_pop(p_stack: Stack) -> STACK_ITEM_T:
    assert not stack_is_empty(p_stack)
    item = p_stack.p_items[p_stack.top]
    p_stack.top -= 1
    return item


# Peek the top item without popping
def stack_peek(p_stack: Stack) -> STACK_ITEM_T:
    assert not stack_is_empty(p_stack)
    return p_stack.p_items[p_stack.top]
