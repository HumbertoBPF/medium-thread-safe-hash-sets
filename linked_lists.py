import threading
import time
from abc import ABC, abstractmethod
from typing import Optional


class LinkedListNode:
    def __init__(self, key: int):
        self.key: int = key
        self.next: Optional[LinkedListNode] = None


class LinkedList(ABC):
    def __init__(self):
        self.head: Optional[LinkedListNode] = None
        self.length: int = 0

    @abstractmethod
    def lookup(self, key: int) -> bool:
        """
        Searches for a node with the given key.
        :param key: key to be searched on the linked list
        :return: a boolean indicating whether the node is present in the list
        """
        pass

    @abstractmethod
    def insert(self, key: int):
        """
        Inserts a node with the provided key at the beginning (head) of the linked list.
        :param key: key to be inserted into the list.
        """
        pass

    @abstractmethod
    def delete(self, key: int) -> bool:
        """
        Deletes a node with the provided key from the linked list if it exists.
        :param key: key to be inserted into the list.
        :return: boolean indicating if the item was deleted from the list.
        """
        pass

    @abstractmethod
    def traversal(self):
        """
        Traverses the linked list printing all its nodes.
        """
        pass

    def clear(self):
        self.head = None
        self.length = 0


class StandardLinkedList(LinkedList):
    def lookup(self, key: int) -> bool:
        current_node = self.head

        while current_node is not None:
            if current_node.key == key:
                return True
            current_node = current_node.next

        return False

    def insert(self, key: int):
        new_node = LinkedListNode(key=key)
        old_head = self.head
        new_node.next = old_head
        # Delay to force race condition
        # time.sleep(0.1)
        self.head = new_node
        self.length += 1

    def delete(self, key: int) -> bool:
        current_node = self.head
        previous_node = None

        while current_node is not None:
            if current_node.key == key:
                if previous_node is None:
                    self.head = current_node.next
                    current_node.next = None
                else:
                    previous_node.next = current_node.next
                    current_node.next = None
                return True
            previous_node = current_node
            current_node = current_node.next

        return False

    def traversal(self):
        current_node = self.head

        while current_node is not None:
            print(current_node.key, end=" -> ")
            current_node = current_node.next

        print("")


class ThreadSafeLinkedList(StandardLinkedList):
    def __init__(self):
        super().__init__()
        self.lock: threading.Lock = threading.Lock()

    def lookup(self, key: int) -> bool:
        self.lock.acquire()
        found = super().lookup(key=key)
        self.lock.release()
        return found

    def insert(self, key: int):
        self.lock.acquire()
        super().insert(key=key)
        self.lock.release()

    def delete(self, key: int) -> bool:
        self.lock.acquire()
        deleted = super().delete(key=key)
        self.lock.release()
        return deleted

    def traversal(self):
        self.lock.acquire()
        super().traversal()
        self.lock.release()

# We will not use the hand-over-hand linked list (even though you can try it out if you wish)
