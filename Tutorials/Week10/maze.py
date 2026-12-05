"""Exploring a maze with a stack (Python port of src/Maze.c / Maze.h)."""
from __future__ import annotations

import enum
import os
import random

from stack import (create_stack, release_stack, stack_is_empty, stack_peek,
                   stack_pop, stack_push)

ROWS = 10
COLS = 10


# The state of a position in the maze:
#      NOT_VISITED -> TO_RIGHT -> TO_DOWN -> TO_LEFT -> TO_UP -> FINISHED
class PositionState(enum.IntFlag):
    # This position has not been visited yet
    NOT_VISITED = 0
    # go to visit the adjacent rightward position
    TO_RIGHT = 1
    # go to visit the adjacent downward position
    TO_DOWN = 2
    # go to visit the adjacent leftward position
    TO_LEFT = 4
    # go to visit the adjacent upward position
    TO_UP = 8
    # We have explored all four directions of the current position,
    FINISHED = 0x0F


NOT_VISITED = PositionState.NOT_VISITED
TO_RIGHT = PositionState.TO_RIGHT
TO_DOWN = PositionState.TO_DOWN
TO_LEFT = PositionState.TO_LEFT
TO_UP = PositionState.TO_UP
FINISHED = PositionState.FINISHED

# Command line

# see https://en.wikipedia.org/wiki/Arrows_(Unicode_block)
right_arrow_unicode_str = "\u2192"
down_arrow_unicode_str = "\u2193"
left_arrow_unicode_str = "\u2190"
up_arrow_unicode_str = "\u2191"

# https://www.fileformat.info/info/unicode/char/1f5fc/index.htm
tower_unicode_str = "\U0001F5FC"

# Html
# see https://en.wikipedia.org/wiki/Arrows_(Unicode_block)
right_arrow_html = "&#x2192;"
down_arrow_html = "&#x2193;"
left_arrow_html = "&#x2190;"
up_arrow_html = "&#x2191;"

# https://www.fileformat.info/info/unicode/char/1f5fc/index.htm
tower_html = "&#128508;"


# The information about a position in the maze
class PositionInfo:
    def __init__(self) -> None:
        # blocked:  1
        # not blocked: 0,
        self.blocked: int = 0

        # ######### used when exploring the maze #######
        # which row
        self.r: int = 0
        # which col
        self.c: int = 0
        # the state of the current position
        self.state: PositionState = NOT_VISITED
        # refers to a unicode string, e.g., up_arrow_unicode_str
        self.dir_str: str | None = None
        self.dir_str_html: str | None = None


_map = [
    [1, 1, 1, 1, 0, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 0, 0, 1],
    [1, 0, 1, 0, 0, 0, 1, 0, 0, 1],
    [1, 0, 1, 0, 0, 1, 1, 1, 1, 1],
    [1, 0, 1, 1, 1, 0, 0, 0, 0, 0],
    [1, 0, 0, 0, 1, 0, 0, 1, 0, 0],
    [1, 0, 1, 1, 1, 0, 1, 0, 1, 0],
    [1, 0, 0, 0, 0, 0, 1, 1, 1, 0],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0],
]

maze: list[list[PositionInfo]] = [[PositionInfo() for _ in range(COLS)] for _ in range(ROWS)]

p_start_pos: PositionInfo = maze[1][0]

# For print_maze()
_cnt = 0


def _init_maze() -> None:
    global _cnt
    for r in range(ROWS):
        for c in range(COLS):
            maze[r][c].blocked = _map[r][c]
            maze[r][c].r = r
            maze[r][c].c = c
            maze[r][c].state = NOT_VISITED
            maze[r][c].dir_str = None
            maze[r][c].dir_str_html = None
    _cnt = 0


def _is_legal_position(r: int, c: int) -> bool:
    return 0 <= r < ROWS and 0 <= c < COLS


def _is_exit_position(r: int, c: int) -> bool:
    if _is_legal_position(r, c):
        return r == ROWS - 2 and c == COLS - 1
    return False


_img_cnt = 0


def _print_maze(step_name: str) -> None:
    global _cnt, _img_cnt
    print(f"-------------------------  {step_name} {_cnt} ----------------------------")
    _cnt += 1

    for r in range(ROWS):
        for c in range(COLS):
            if maze[r][c].blocked:
                print("X   ", end="")
            elif _is_exit_position(r, c):
                print(f"{tower_unicode_str}   ", end="")
            else:
                if maze[r][c].dir_str is not None:
                    print(f"{maze[r][c].dir_str}   ", end="")
                else:
                    print("    ", end="")
        if r == ROWS - 1:
            print()
        else:
            print("\n")
    print("---------------------------------------------------------------\n\n")
    # generate an image
    maze_gen_one_image("maze", "images/HtmlMaze", _img_cnt)
    _img_cnt += 1


def _push_adjacent_position(p_stack, r: int, c: int, init_state: PositionState) -> None:
    """
    If (r, c) is a legal position, it is not blocked and it has not been explored yet,
    then
        push its position information onto the data stack
    """
    if _is_legal_position(r, c):
        if not maze[r][c].blocked and maze[r][c].state == NOT_VISITED:
            p_pos = maze[r][c]
            p_pos.state = init_state
            stack_push(p_stack, p_pos)


def explore_maze() -> None:
    """
    State transition:

       TO_RIGHT -> TO_DOWN -> TO_LEFT -> TO_UP -> FINISHED
    """
    p_stack = create_stack()
    # Initialize the maze
    _init_maze()

    step_name = "Step"
    _print_maze(step_name)
    # Push the start position
    p_start_pos.state = TO_RIGHT
    stack_push(p_stack, p_start_pos)

    while not stack_is_empty(p_stack):
        p_cur_pos: PositionInfo = stack_peek(p_stack)
        if _is_exit_position(p_cur_pos.r, p_cur_pos.c):
            break
        if p_cur_pos.state == TO_RIGHT:
            p_cur_pos.dir_str = right_arrow_unicode_str
            p_cur_pos.dir_str_html = right_arrow_html
            _push_adjacent_position(p_stack, p_cur_pos.r, p_cur_pos.c + 1, TO_RIGHT)
            # When this position becomes the top element on the stack,
            # we need to go downward.
            p_cur_pos.state = TO_DOWN
        elif p_cur_pos.state == TO_DOWN:
            p_cur_pos.dir_str = down_arrow_unicode_str
            p_cur_pos.dir_str_html = down_arrow_html
            _push_adjacent_position(p_stack, p_cur_pos.r + 1, p_cur_pos.c, TO_RIGHT)
            # When this position becomes the top element on the stack,
            # we need to go leftward.
            p_cur_pos.state = TO_LEFT
        elif p_cur_pos.state == TO_LEFT:
            p_cur_pos.dir_str = left_arrow_unicode_str
            p_cur_pos.dir_str_html = left_arrow_html
            _push_adjacent_position(p_stack, p_cur_pos.r, p_cur_pos.c - 1, TO_RIGHT)
            # When this position becomes the top element on the stack,
            # we need to go upward.
            p_cur_pos.state = TO_UP
        elif p_cur_pos.state == TO_UP:
            p_cur_pos.dir_str = up_arrow_unicode_str
            p_cur_pos.dir_str_html = up_arrow_html
            _push_adjacent_position(p_stack, p_cur_pos.r - 1, p_cur_pos.c, TO_RIGHT)
            # When this position becomes the top element on the stack,
            # we have finished all directions.
            p_cur_pos.state = FINISHED
        elif p_cur_pos.state == FINISHED:
            p_cur_pos.dir_str = None
            p_cur_pos.dir_str_html = None
            stack_pop(p_stack)
        _print_maze(step_name)

    release_stack(p_stack)
    _print_maze(step_name)


# The C version disables the following code with "#if 0".
# Here it is kept as an unused string literal; complete Q1-Q5 and turn it into code.
"""
def _next_unexplored_state(p_cur_pos: PositionInfo) -> PositionState:
    '''
    This function returns the next unexplored state randomly and also updates p_cur_pos.state.
    '''
    state = int(p_cur_pos.state)
    assert p_cur_pos.state != FINISHED
    # randomly generate an integer x in {0, 1, 2, 3},
    # such that (1 << x) represents a state which has not been explored yet.
    while True:
        x = random.randrange(0, 2**31)   # C: random()
        x %= 4
        if ((1 << x) & state) == 0:
            break

    next_state = PositionState(1 << x)
    p_cur_pos.state |= next_state
    return next_state


def explore_maze_randomly() -> None:
    p_stack = create_stack()
    # Initialize the maze
    _init_maze()
    step_name = "Random Step"
    _print_maze(step_name)

    # p_start_pos.state = NOT_VISITED
    stack_push(p_stack, p_start_pos)

    while not stack_is_empty(p_stack):
        p_cur_pos = stack_peek(p_stack)
        if _is_exit_position(p_cur_pos.r, p_cur_pos.c):
            break
        if p_cur_pos.state != FINISHED:
            next_state = ______Q1______
        else:
            next_state = FINISHED

        if next_state == TO_RIGHT:
            p_cur_pos.dir_str = right_arrow_unicode_str
            p_cur_pos.dir_str_html = right_arrow_html
            ______Q2______
        elif next_state == TO_DOWN:
            p_cur_pos.dir_str = down_arrow_unicode_str
            p_cur_pos.dir_str_html = down_arrow_html
            ______Q3______
        elif next_state == TO_LEFT:
            p_cur_pos.dir_str = left_arrow_unicode_str
            p_cur_pos.dir_str_html = left_arrow_html
            ______Q4______
        elif next_state == TO_UP:
            p_cur_pos.dir_str = up_arrow_unicode_str
            p_cur_pos.dir_str_html = up_arrow_html
            ______Q5______
        elif next_state == FINISHED:
            p_cur_pos.dir_str = None
            p_cur_pos.dir_str_html = None
            stack_pop(p_stack)
        _print_maze(step_name)

    release_stack(p_stack)
    _print_maze(step_name)
"""


# ############################ Maze2Dot (for visualizing the algorithm) ##################################

def _print_html_table(dot_file) -> None:
    dot_file.write('<table border="0" cellborder="1" cellspacing="0" cellpadding="0"> \n')
    for r in range(ROWS):
        dot_file.write("<tr> \n")
        for c in range(COLS):
            if maze[r][c].blocked:
                # Green block
                dot_file.write('<td width="30" height="30" bgcolor="green"></td> \n')
            elif _is_exit_position(r, c):
                dot_file.write(f'<td width="30" height="30">{tower_html}</td> \n')
            else:
                p_cur_pos = maze[r][c]
                if p_cur_pos.dir_str_html:
                    dot_file.write(f'<td width="30" height="30">{p_cur_pos.dir_str_html}</td> \n')
                else:
                    dot_file.write('<td width="30" height="30" bgcolor="white"></td> \n')
        dot_file.write("</tr> \n")
    dot_file.write("</table> \n")


def maze2dot(file_path: str, graph_name: str, display_visited: bool) -> None:
    """Dot Files"""
    try:
        dot_file = open(file_path, "w")
    except OSError:
        return
    with dot_file:
        dot_file.write(f"digraph {graph_name} {{ \n")
        dot_file.write("Maze [shape=none, margin=0, label=< \n")

        _print_html_table(dot_file)

        dot_file.write("  >]; \n")
        dot_file.write("} \n")


def maze_gen_one_image(graph_name: str, file_name: str, seq_no: int) -> None:
    dot_file_name = f"{file_name}_{seq_no:04d}.dot"
    png_file_name = f"{file_name}_{seq_no:04d}.png"

    maze2dot(dot_file_name, graph_name, True)

    command = f"dot -T png {dot_file_name} -o {png_file_name}"
    # print(command)

    # Execute the command in a child process (fork() + exec() on Linux)
    os.system(command)
