"""
    A vector "template" in Python.

    In C (see the original src/Vector.h), macros such as VectorDefinition(long, 64) paste the
    type name into identifiers (longVectorAppend, doubleVectorAppend, ...) and generate one copy
    of the code per element type -- compile-time polymorphism without type checking.

    Python's analogue is a generic class (typing.Generic / TypeVar). There is only one copy of the
    code at run time; the type parameter (Vector[int], Vector[float]) is used by static type checkers
    such as mypy, similar to the stronger checking offered by C++ templates.

    The macro-generated function names are kept as module-level helpers
    (create_vector, vector_append, ...) so that the code maps to the C tutorial.
    Like the C version, the storage is a fixed-size array (a Python list of slots) whose
    capacity doubles when it is full.
"""
from __future__ import annotations

from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class Vector(Generic[T]):
    # C: struct Vector(type) { long capacity; long count; type *pItems; };
    def __init__(self, initial_vector_size: int) -> None:
        self.capacity: int = initial_vector_size
        self.count: int = 0
        self.p_items: list[Optional[T]] = [None] * initial_vector_size


# C: VectorDefinition(long, 64) / VectorDefinition(double, 32)
LONG_INITIAL_VECTOR_SIZE = 64
DOUBLE_INITIAL_VECTOR_SIZE = 32


def create_vector(initial_vector_size: int) -> Vector[T]:
    # C: CreateVector(type)(void); the initial size was a macro argument.
    return Vector(initial_vector_size)


def release_vector(p_vec: Optional[Vector[T]]) -> None:
    # C: free(pVec->pItems); free(pVec);  -- Python's garbage collector does the work.
    if p_vec is not None:
        p_vec.p_items = []
        p_vec.capacity = 0
        p_vec.count = 0


def vector_increase_capacity(p_vec: Vector[T]) -> None:
    new_items: list[Optional[T]] = [None] * (p_vec.capacity * 2)
    new_items[:p_vec.capacity] = p_vec.p_items  # C: memcpy()
    p_vec.capacity *= 2
    p_vec.p_items = new_items


def vector_add(p_vec: Vector[T], index: int, element: T) -> None:
    assert 0 <= index <= p_vec.count
    if p_vec.capacity == p_vec.count:
        vector_increase_capacity(p_vec)
    for i in range(p_vec.count - 1, index - 1, -1):
        p_vec.p_items[i + 1] = p_vec.p_items[i]
    p_vec.p_items[index] = element
    p_vec.count += 1


def vector_append(p_vec: Vector[T], element: T) -> None:
    vector_add(p_vec, p_vec.count, element)


def vector_remove(p_vec: Vector[T], index: int) -> T:
    assert 0 <= index < p_vec.count
    element = p_vec.p_items[index]
    for i in range(index + 1, p_vec.count):
        p_vec.p_items[i - 1] = p_vec.p_items[i]
    p_vec.count -= 1
    return element  # type: ignore[return-value]


def vector_get(p_vec: Vector[T], index: int) -> T:
    assert 0 <= index < p_vec.count
    return p_vec.p_items[index]  # type: ignore[return-value]


def vector_set(p_vec: Vector[T], index: int, element: T) -> T:
    assert 0 <= index < p_vec.count
    old = p_vec.p_items[index]
    p_vec.p_items[index] = element
    return old  # type: ignore[return-value]


def vector_size(p_vec: Vector[T]) -> int:
    return p_vec.count
