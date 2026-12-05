"""
Python port of src/Stack.c / src/Stack.h  (an array-based stack)
"""
import os

# number of items, not in bytes
INITIAL_STACK_SIZE = 64

# the top position when a stack is empty
TOP_POS_FOR_EMPTY_STACK = -1

# sizeof(STACK_ITEM_T) in C (long), used to emulate item addresses in the dot files
_ITEM_SIZE = 8


class Stack:
    """The type definition of our Stack"""

    def __init__(self) -> None:
        # the current capacity size of a stack, in the number of items, not in bytes
        self.size: int = INITIAL_STACK_SIZE
        # the stack top position
        self.top: int = TOP_POS_FOR_EMPTY_STACK
        # p_items refers to a fixed-size array (a Python list of 'size' slots),
        # like the heap array allocated by malloc() in C
        self.p_items: list[int] = [0] * INITIAL_STACK_SIZE


# Test whether the stack is full
def _stack_is_full(p_stack: Stack) -> bool:
    return p_stack.top == p_stack.size - 1


# Test whether the stack is empty
def stack_is_empty(p_stack: Stack) -> bool:
    return p_stack.top == TOP_POS_FOR_EMPTY_STACK


# Create a stack
def create_stack() -> Stack:
    return Stack()


# Release the heap space (done by the garbage collector in Python)
def release_stack(p_stack: Stack) -> None:
    if p_stack:
        p_stack.p_items = []


# Push an item onto/at the top of the stack
def stack_push(p_stack: Stack, item: int) -> None:
    if _stack_is_full(p_stack):
        #   Please complete the following code in Q1-Q5.
        #
        #   Q1. allocate a new (larger) array of 2 * size slots,
        #       and save it in a variable named as new_items
        #       (in C: call malloc())
        #
        #   Q2. copy the items in p_stack.p_items to new_items
        #       (in C: call memcpy(); for help, please type 'man memcpy' in the command line.)
        #
        #   Q3. release the unused old array
        #       (in C: call free(); in Python simply drop the reference)
        #   Q4. double the capacity size of the stack
        #   Q5. let p_stack.p_items refer to the array allocated in Q1
        #
        #   You need to echo these questions in our weekly Quiz.
        #   Our tutors will NOT answer these questions in the tutorial.
        #
        #   To test the code you have completed, you can set INITIAL_STACK_SIZE to be 2 (line 7 in stack.py)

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
def stack_pop(p_stack: Stack) -> int:
    assert not stack_is_empty(p_stack)
    item = p_stack.p_items[p_stack.top]
    p_stack.top -= 1
    return item


# Peek the top item without popping
def stack_peek(p_stack: Stack) -> int:
    assert not stack_is_empty(p_stack)
    return p_stack.p_items[p_stack.top]


############################## Stack2Dot (for visualizing the algorithm) ###############################

def _item_addr(p_stack: Stack, idx: int) -> str:
    """
    Emulate the C pointer 'pStack->pItems + idx' printed with %p.
    id() of the list stands in for the base address of the heap array.
    """
    return hex(id(p_stack.p_items) + idx * _ITEM_SIZE)


def stack_to_dot(p_stack: Stack, file_path: str, graph_name: str, display_visited: int) -> None:
    """Dot Files"""
    # FIXME:  check sanity of the parameters.
    with open(file_path, "w") as dot_file:
        dot_file.write("digraph %s {\n" % graph_name)
        dot_file.write("rankdir=\"LR\";\n")

        # (STACK_ITEM_T *) (-8) and (STACK_ITEM_T *) (-16) in C
        pseudo_stack_node = "0xfffffffffffffff8"
        pseudo_top_node = "0xfffffffffffffff0"

        cur = 0

        if stack_is_empty(p_stack):
            dot_file.write("\"%s\" [label=\"size=%d, n=0\"] \n" % (pseudo_stack_node, p_stack.size))
        else:
            dot_file.write("\"%s\" -> \"%s\" [style=invis] \n" % (pseudo_stack_node, _item_addr(p_stack, 0)))
            dot_file.write("\"%s\" [label=\"size=%d, n=%d\"] \n" % (pseudo_stack_node, p_stack.size, p_stack.top + 1))

        while cur <= p_stack.top:
            # test whether there is a successor
            if cur + 1 <= p_stack.top:
                dot_file.write("\"%s\" -> \"%s\" [style=invis] \n" % (_item_addr(p_stack, cur), _item_addr(p_stack, cur + 1)))
            # draw the current node
            dot_file.write("\"%s\" [label=\"%d\"] [shape=box] \n" % (_item_addr(p_stack, cur), p_stack.p_items[cur]))
            # draw the top index
            if cur == p_stack.top:
                dot_file.write("\"%s\" -> \"%s\" [color=orange] \n" % (pseudo_top_node, _item_addr(p_stack, cur)))
                dot_file.write("\"%s\" [label=\"top=%d\"] [shape=hexagon]\n" % (pseudo_top_node, cur))
            cur += 1
        dot_file.write("}\n")


def stack_gen_one_image(p_stack: Stack, graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = "%s_%04d.dot" % (file_name, seq_no)
    png_file_name = "%s_%04d.png" % (file_name, seq_no)

    stack_to_dot(p_stack, dot_file_name, graph_name, 1)

    command = "dot -T png %s -o %s" % (dot_file_name, png_file_name)
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
