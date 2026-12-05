"""
Python port of CounterLock.c / CounterNoLock.c

    N_THREADS threads increase a shared global 'counter' N_LOOPS times each.

    USE_OUR_MUTEX_LOCK = True   (CounterLock.c)    counter == 8000000 every time
    USE_OUR_MUTEX_LOCK = False  (CounterNoLock.c)  a data race: updates can be lost

    'counter = counter + 1' is NOT atomic, even in Python. It is compiled into
    several bytecode instructions (load counter, add 1, store counter),
    similar to the machine code in C:

        Register1 = counter
        Register1 = Register1 + 1
        counter = Register1

    NOTE on CPython's GIL (Global Interpreter Lock):
        Only one thread executes Python bytecode at a time, and CPython only
        switches threads at certain points (every sys.getswitchinterval()
        seconds = 5 ms by default, checked at function calls/loop back-edges).
        So in CPython the race window is much smaller than in C on a multi-core
        CPU, and the no-lock version may print 8000000 on some runs/versions.
        To make the race visible we (1) read 'counter' into a local variable and
        call a tiny function before writing it back (a switch point between the
        load and the store, like being interrupted between two machine
        instructions), and (2) use a very small switch interval in the no-lock version.
        With the lock, 8 threads contending for one mutex (plus the GIL) makes
        counter_lock.py slow in CPython (tens of seconds); the result is correct.
        On a free-threaded build (python3.13t, no GIL) the race behaves like C.
"""
import sys
import threading

N_LOOPS = 1000 * 1000

N_THREADS = 8

# mutually exclusive
mutex = threading.Lock()
# ticket counter
counter = 0

USE_OUR_MUTEX_LOCK = True


def _add_one(x: int) -> int:
    # a function call: a point where CPython may switch to another thread
    return x + 1


def run(arg: int) -> None:
    """Increase the counter."""
    global counter
    for i in range(N_LOOPS):
        if USE_OUR_MUTEX_LOCK:
            with mutex:                  # pthread_mutex_lock(&mutex); ... pthread_mutex_unlock(&mutex);
                tmp = counter            # Register = counter
                counter = _add_one(tmp)  # Register = Register + 1; counter = Register
        else:
            tmp = counter                # Register = counter
            counter = _add_one(tmp)      # Register = Register + 1; counter = Register


def main() -> None:
    if not USE_OUR_MUTEX_LOCK:
        # make thread switches (and thus the race) much more frequent under the GIL
        # (not done with the lock: it would only make the program very slow)
        sys.setswitchinterval(1e-6)

    workers = []
    for k in range(N_THREADS):
        # like pthread_create(&workers[k], NULL, run, (void *) k)
        t = threading.Thread(target=run, args=(k,))
        t.start()
        workers.append(t)
    # The main thread waits until all sub-threads have finished.
    for t in workers:
        t.join()
    print("counter == %d" % counter)


if __name__ == "__main__":
    main()
