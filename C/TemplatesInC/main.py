from vector import (DOUBLE_INITIAL_VECTOR_SIZE, LONG_INITIAL_VECTOR_SIZE, Vector,
                    create_vector, release_vector, vector_append, vector_get,
                    vector_size)


# C: PrintVector(long) -> printf("%ld ")
def print_long_vector(p_vec: Vector[int]) -> None:
    for i in range(vector_size(p_vec)):
        print(f"{vector_get(p_vec, i)} ", end="")
    print()


# C: PrintVector(double) -> printf("%f ")
def print_double_vector(p_vec: Vector[float]) -> None:
    for i in range(vector_size(p_vec)):
        print(f"{vector_get(p_vec, i):f} ", end="")
    print()


def main() -> int:
    # a vector of integers
    p_vec1: Vector[int] = create_vector(LONG_INITIAL_VECTOR_SIZE)
    vector_append(p_vec1, 10)
    vector_append(p_vec1, 20)
    print_long_vector(p_vec1)
    release_vector(p_vec1)

    # a vector of doubles
    p_vec2: Vector[float] = create_vector(DOUBLE_INITIAL_VECTOR_SIZE)
    vector_append(p_vec2, 300.0)
    vector_append(p_vec2, 3.14)
    print_double_vector(p_vec2)
    release_vector(p_vec2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
