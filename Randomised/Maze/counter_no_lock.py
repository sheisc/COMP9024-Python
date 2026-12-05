"""
Python port of CounterNoLock.c

    The same program as counter_lock.py, but with USE_OUR_MUTEX_LOCK disabled
    (like '//#define USE_OUR_MUTEX_LOCK' in CounterNoLock.c).

    See the note about CPython's GIL in counter_lock.py.
"""
import counter_lock

if __name__ == "__main__":
    counter_lock.USE_OUR_MUTEX_LOCK = False
    counter_lock.main()
