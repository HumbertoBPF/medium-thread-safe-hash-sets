import threading
from abc import ABC, abstractmethod
from typing import List

from linked_lists import StandardLinkedList, ThreadSafeLinkedList


class HashSet(ABC):
    def __init__(self, nb_buckets):
        super().__init__()
        self.buckets: List[StandardLinkedList] = []
        self.nb_buckets = nb_buckets

        for _ in range(nb_buckets):
            linked_list = StandardLinkedList()
            self.buckets.append(linked_list)

    @abstractmethod
    def insert(self, key: int):
        """
        Inserts a key pair into the hash set.
        :param key: key to be inserted
        """
        pass

    @abstractmethod
    def remove(self, key: int) -> bool:
        """
        Inserts a key pair into the hash set.
        :param key: key to be inserted
        :return: a boolean indicating if the item was found and removed from the hash set
        """
        pass

    @abstractmethod
    def lookup(self, key: int) -> bool:
        """
        Checks whether the specified key is in the hash set.
        :param key: key for lookup
        :return: a boolean indicating if the key is in the set.
        """
        pass

    def hash_function(self, key: int) -> int:
        return key % self.nb_buckets

    def __str__(self) -> str:
        str_hash_set = "{"
        for bucket in self.buckets:
            current_node = bucket.head
            while current_node is not None:
                if str_hash_set != "{":
                    str_hash_set += ", "
                str_hash_set += str(current_node.key)
                current_node = current_node.next

        str_hash_set += "}"
        return str_hash_set


class StandardHashSet(HashSet):
    def insert(self, key: int):
        # Insert only if the key has not already been inserted in the hash set (to avoid duplicates)
        if not self.lookup(key=key):
            bucket_idx = self.hash_function(key)
            bucket = self.buckets[bucket_idx]
            bucket.insert(key=key)

    def remove(self, key: int) -> bool:
        bucket_idx = self.hash_function(key)
        bucket = self.buckets[bucket_idx]
        return bucket.delete(key=key)

    def lookup(self, key: int) -> bool:
        bucket_idx = self.hash_function(key)
        bucket = self.buckets[bucket_idx]
        return bucket.lookup(key=key)


class ThreadSafeHashSetSingleLock(StandardHashSet):
    def __init__(self, nb_buckets):
        super().__init__(nb_buckets=nb_buckets)
        self.lock: threading.Lock = threading.Lock()

    def insert(self, key: int):
        self.lock.acquire()
        # Insert only if the key has not already been inserted in the hash set (to avoid duplicates)
        if not super().lookup(key=key):
            bucket_idx = self.hash_function(key)
            bucket = self.buckets[bucket_idx]
            bucket.insert(key=key)
        self.lock.release()

    def remove(self, key: int) -> bool:
        self.lock.acquire()
        bucket_idx = self.hash_function(key)
        bucket = self.buckets[bucket_idx]
        deleted = bucket.delete(key=key)
        self.lock.release()
        return deleted

    def lookup(self, key: int) -> bool:
        self.lock.acquire()
        found = super().lookup(key=key)
        self.lock.release()
        return found


class ThreadSafeHashSetOneLockPerBucket(StandardHashSet):
    def __init__(self, nb_buckets):
        # Here the buckets are thread-safe linked lists
        # This allocates one lock per bucket, increasing the parallelism of the data structure since threads
        # do not block each other as long as they hit different buckets
        self.buckets: List[ThreadSafeLinkedList] = []
        self.nb_buckets = nb_buckets

        for _ in range(nb_buckets):
            linked_list = ThreadSafeLinkedList()
            self.buckets.append(linked_list)
