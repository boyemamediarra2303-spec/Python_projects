from datetime import timedelta
from exceptions import EmptyQueueError, EmptyStackError
class Node:
    def __init__(self, value):
        self.value= value
        self.next = None 
class LinkedQueue:
    def __init__(self):
        self.head= None
        self.tail = None
        self._size = 0

    def is_empty(self):
        if self._size == 0 or self.head is None:
            return True
        return False

    def __len__(self):
        return self._size

    def enqueue(self, value):
        new_node = Node(value)
        if self.is_empty():
            self.head = new_node
            self.tail= new_node
        else:
            self.tail.next =new_node
            self.tail = new_node
        self._size += 1
    
    def dequeue(self):
        if self.is_empty():
            raise EmptyQueueError("Queue is empty")
        head_value = self.head.value
        self.head = self.head.next
        self._size -= 1
        if self.head is None:
            self.tail = None 
        return head_value

    def peek(self):
        if self.is_empty():
            raise EmptyQueueError("Queue isempty")
        return self.head.value

    def clear(self):
        self.head = None
        self.tail = None
        self._size = 0

    def __iter__(self):
        current = self.head
        while current is not None:
            yield  current.value
            current = current.next 
        # (Using 'current' ensures self.head is untouched so iterating never consumes the queue!)

class Stack:
    def __init__(self):
        self._items = []

    def push(self, value):
        self._items.append(value)

    def pop(self):
        if self.is_empty():
            raise EmptyStackError("Stack is empty")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise EmptyStackError("Stack is empty")
        return self._items[-1]

    def is_empty(self):
        if len(self._items) == 0:
            return True
        return False

    def __len__(self):
        return len(self._items)

    def __iter__(self):
        yield from reversed(self._items)

class TransactionWindow:
    def __init__(self):
        self._queue = LinkedQueue()
        self._total = 0.0

    @property
    def total(self):
        return self._total

    @property
    def count(self):
        return len(self._queue)

    def add(self, txn):
        self._queue.enqueue(txn)
        self._total += txn.amount

    def expire(self, now, max_age_hours):
        cutoff = timedelta(hours=max_age_hours)
        removed_count= 0 
        while not self._queue.is_empty()and (now- self._queue.peek().timestamp) > cutoff:
            old_txn = self._queue.dequeue()
            self._total -= old_txn.amount
            removed_count += 1
        if self._queue.is_empty():
            self._total = 0.0
        return removed_count


    def clear(self):
        self._queue.clear()
        self._total = 0.0


    def transactions(self):
        return list(self._queue)
