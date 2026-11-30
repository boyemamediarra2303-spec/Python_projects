from datetime import datetime, timedelta
from check import raises
from exceptions import EmptyQueueError, EmptyStackError
from structures import Node, LinkedQueue, Stack, TransactionWindow
from transaction import Transaction
 
# --- Node
n = Node(5)
assert n.value == 5 and n.next is None
 
# --- LinkedQueue (you may NOT use collections.deque or list.pop(0) inside it)
q = LinkedQueue()
assert q.is_empty() and len(q) == 0 and list(q) == []
for x in [1, 2, 3]:
    q.enqueue(x)
assert len(q) == 3 and q.peek() == 1 and list(q) == [1, 2, 3]
assert q.dequeue() == 1 and list(q) == [2, 3] and len(q) == 2
assert q.dequeue() == 2 and q.dequeue() == 3
assert q.is_empty()
assert raises(EmptyQueueError, q.dequeue)
assert raises(EmptyQueueError, q.peek)
 
# the classic linked-list bug: what happens to the tail pointer when the queue empties?
q.enqueue("a"); q.enqueue("b")
assert list(q) == ["a", "b"]
q.dequeue(); q.dequeue()
q.enqueue("c")
assert list(q) == ["c"] and len(q) == 1 and q.peek() == "c"
q.enqueue("d")
assert list(q) == ["c", "d"]
q.clear()
assert q.is_empty() and len(q) == 0 and list(q) == []
q.enqueue("e")
assert list(q) == ["e"]
 
# iterating must not consume the queue
q2 = LinkedQueue()
for i in range(5):
    q2.enqueue(i)
assert list(q2) == [0, 1, 2, 3, 4] and list(q2) == [0, 1, 2, 3, 4] and len(q2) == 5
 
# scale check: 100,000 items, order preserved
big = LinkedQueue()
for i in range(100_000):
    big.enqueue(i)
assert len(big) == 100_000 and big.peek() == 0 and big.dequeue() == 0 and big.peek() == 1
last = None
while not big.is_empty():
    last = big.dequeue()
assert last == 99_999 and len(big) == 0
 
# --- Stack
s = Stack()
assert s.is_empty() and len(s) == 0
for x in [1, 2, 3]:
    s.push(x)
assert s.peek() == 3 and len(s) == 3 and list(s) == [3, 2, 1]       # iteration goes top -> bottom
assert s.pop() == 3 and s.pop() == 2 and list(s) == [1]
assert s.pop() == 1 and s.is_empty()
assert raises(EmptyStackError, s.pop)
assert raises(EmptyStackError, s.peek)
 
# --- TransactionWindow: a queue of Transaction objects with an O(1) running total
t0 = datetime(2026, 3, 1, 8, 0)
def txn(i, hours, amount, minutes=0):
    return Transaction(f"W{i}", "A1", "CP", t0 + timedelta(hours=hours, minutes=minutes), amount)
 
w = TransactionWindow()
assert w.count == 0 and w.total == 0
w.add(txn(1, 0, 1_000_000)); w.add(txn(2, 12, 2_000_000)); w.add(txn(3, 24, 3_000_000))
assert w.count == 3 and w.total == 6_000_000
 
# a transaction exactly 24h old is KEPT (the boundary is inclusive)
assert w.expire(t0 + timedelta(hours=24), 24) == 0 and w.count == 3
# one minute later the oldest one is 24h01m old and must go; expire() returns how many it removed
assert w.expire(t0 + timedelta(hours=24, minutes=1), 24) == 1
assert w.count == 2 and w.total == 5_000_000
assert [t.transaction_id for t in w.transactions()] == ["W2", "W3"]
# expiry can remove several at once, and the total follows
assert w.expire(t0 + timedelta(hours=100), 24) == 2 and w.count == 0 and w.total == 0
 
w.add(txn(4, 0, 500)); w.clear()
assert w.count == 0 and w.total == 0
w.add(txn(5, 0, 100))
snapshot = w.transactions(); snapshot.clear()
assert w.count == 1                                              # transactions() returns a COPY
assert raises(AttributeError, setattr, w, "total", 5)            # total is read-only
print("Part 3 OK")