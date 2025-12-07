import threading
from datetime import datetime
from typing import Callable

import matplotlib.pyplot as plt

from hash_sets import HashSet, StandardHashSet, ThreadSafeHashSetSingleLock, ThreadSafeHashSetOneLockPerBucket

NB_BUCKETS = 10 ** 6


def test_hash_set():
    hash_set = set()

    # Adds the integer 42 to the hash set
    print("Adds the integer 42 to the hash set")
    hash_set.add(42)

    print("Is the item 42 in the hash set?", 42 in hash_set)
    print("Is the item 1 in the hash set?", 1 in hash_set)

    # It is fine to add an item again to the set, but it has no effect
    print("Adds the integer 42 to the hash set AGAIN (no-op)")
    hash_set.add(42)

    print("Is the item 42 in the hash set?", 42 in hash_set)
    print("Is the item 1 in the hash set?", 1 in hash_set)

    # Adds the integer 1 to the hash set
    print("Adds the integer 1 to the hash set")
    hash_set.add(1)

    print("Is the item 42 in the hash set?", 42 in hash_set)
    print("Is the item 1 in the hash set?", 1 in hash_set)

    # Removes the integer 42 from the hash set
    print("Removes the integer 42 from the hash set")
    hash_set.remove(42)

    print("Is the item 42 in the hash set?", 42 in hash_set)
    print("Is the item 1 in the hash set?", 1 in hash_set)

    # Removing an item that is not in the set results in a KeyError exception
    print("Removing an item that is not in the set results in a KeyError exception")
    try:
        hash_set.remove(42)
    except KeyError:
        print("Key error was caught!")

    # Removes the integer 1 from the hash set
    print("Removes the integer 1 from the hash set")
    hash_set.remove(1)

    print("Is the item 42 in the hash set?", 42 in hash_set)
    print("Is the item 1 in the hash set?", 1 in hash_set)


def test_hash_set_implementation(hash_set: HashSet):
    print("Hash set:", hash_set)

    print("Insert integer 1 to the hash set")
    hash_set.insert(key=1)

    print("Hash set:", hash_set)

    print("Insert integer 2 to the hash set")
    hash_set.insert(key=2)

    print("Hash set:", hash_set)

    print("Insert integer 3 to the hash set")
    hash_set.insert(key=3)

    print("Hash set:", hash_set)

    print("Remove integer 1 from the hash set")
    hash_set.remove(key=1)

    print("Hash set:", hash_set)

    print("Remove integer 2 from the hash set")
    hash_set.remove(key=2)

    print("Hash set:", hash_set)

    print("Remove integer 3 from the hash set")
    hash_set.remove(key=3)

    print("Hash set:", hash_set)


def add_item_to_hash_set_n_times(hash_set: HashSet, n: int, initial_item: int):
    for i in range(initial_item, initial_item + n):
        hash_set.insert(i)


def test_concurrent_hash_set(hash_set: HashSet):
    # Should add integers from 0 to 9 to the hash set
    thread_1 = threading.Thread(target=add_item_to_hash_set_n_times, args=(hash_set, 10, 0))
    # Should add integers from 10 to 19 to the hash set
    thread_2 = threading.Thread(target=add_item_to_hash_set_n_times, args=(hash_set, 10, 10))

    thread_1.start()
    thread_2.start()

    thread_1.join()
    thread_2.join()

    print("Final hash set:", hash_set)


def start_and_measure_threads(threads: list[threading.Thread]):
    """
    Triggers all the threads provided in the input list and measures the time until they complete.
    :param threads: an array of threading.Thread objects.
    :return: the time the threads took to complete.
    """
    initial_time = datetime.now()

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    final_time = datetime.now()
    delta_t_in_seconds = (final_time - initial_time).total_seconds()

    print("delta_t_in_seconds =", delta_t_in_seconds)
    # Return time in milliseconds
    return delta_t_in_seconds


def insert_into_and_remove_from_hash_set(hash_set: HashSet, nb_operations: int):
    """
    Inserts nb_operations times into the provided hash set.
    :param hash_set: hash set to be inserted.
    :param nb_operations: number of operations to be executed.
    """
    for key in range(nb_operations):
        hash_set.insert(key=key)
        hash_set.remove(key=key)


def spawn_threads(hash_set: HashSet, target_func: Callable[[HashSet, int], None], n_threads: int) -> float:
    """
    This function spawns n threads. Each thread runs the target_func into each thread.
    :param hash_set: hash set to be used
    :param target_func: target function to be called in every thread.
    :param n_threads: number of threads to be spawned.
    :return: the time it takes to complete the operations in all involved threads.
    """
    threads = []
    nb_operations = 10 ** 6

    for thread_idx in range(n_threads):
        args = (hash_set, nb_operations)
        threads.append(threading.Thread(target=target_func, args=args))

    return start_and_measure_threads(threads)


def compare_hash_set_implementations():
    """
    Compare the performance of multiple hash set implementations.

    - A regular hash set
    - A standard thread-safe hash set (one lock for the whole data structure)
    - A optimized version of the thread-safe hash set (one lock per bucket)
    """
    n_threads_array = []
    time_standard_array = []
    time_thread_safe_single_lock_array = []
    time_thread_safe_one_lock_per_bucket_array = []

    for n_threads in range(1, 9):
        standard_hash_set = StandardHashSet(nb_buckets=NB_BUCKETS)
        thread_safe_hash_set_single_lock = ThreadSafeHashSetSingleLock(nb_buckets=NB_BUCKETS)
        thread_safe_hash_set_one_lock_per_bucket = ThreadSafeHashSetOneLockPerBucket(nb_buckets=NB_BUCKETS)

        t_standard = spawn_threads(
            hash_set=standard_hash_set,
            target_func=insert_into_and_remove_from_hash_set,
            n_threads=n_threads,
        )
        t_thread_safe_single_lock = spawn_threads(
            hash_set=thread_safe_hash_set_single_lock,
            target_func=insert_into_and_remove_from_hash_set,
            n_threads=n_threads,
        )
        t_thread_safe_one_lock_per_bucket = spawn_threads(
            hash_set=thread_safe_hash_set_one_lock_per_bucket,
            target_func=insert_into_and_remove_from_hash_set,
            n_threads=n_threads,
        )

        n_threads_array.append(n_threads)
        time_standard_array.append(t_standard)
        time_thread_safe_single_lock_array.append(t_thread_safe_single_lock)
        time_thread_safe_one_lock_per_bucket_array.append(t_thread_safe_one_lock_per_bucket)

    fig, ax = plt.subplots()
    ax.plot(n_threads_array, time_standard_array, color="blue", label="Standard Hash Set")
    ax.plot(n_threads_array, time_thread_safe_single_lock_array, color="red", label="Thread-Safe Hash Set (single lock)")
    ax.plot(n_threads_array, time_thread_safe_one_lock_per_bucket_array, color="green", label="Thread-Safe Hash Set (one lock per bucket)")
    ax.legend()

    title = "Comparison between multiple hash set implementations"

    ax.set_title(title)
    ax.set_xlabel("Number of threads")
    ax.set_ylabel("Completion time (seconds)")
    plt.show()


if __name__ == "__main__":
    # test_concurrent_hash_set(hash_set=StandardHashSet(nb_buckets=10))
    # test_concurrent_hash_set(hash_set=ThreadSafeHashSetSingleLock(nb_buckets=10))
    # test_concurrent_hash_set(hash_set=ThreadSafeHashSetOneLockPerBucket(nb_buckets=10))
    # test_hash_set_implementation(hash_set=StandardHashSet(nb_buckets=NB_BUCKETS))
    # test_hash_set_implementation(hash_set=ThreadSafeHashSetSingleLock(nb_buckets=3))
    # test_hash_set_implementation(hash_set=ThreadSafeHashSetOneLockPerBucket(nb_buckets=3))
    compare_hash_set_implementations()
