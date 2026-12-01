from datetime import datetime
from check import raises
from exceptions import InvalidRuleConfigError
from rules import Alert, Rule, StructuringRule, NearThresholdRule
from structures import TransactionWindow
from transaction import Transaction
 
T = 10_000_000
def mk(i, amount, hour=9):
    return Transaction(f"R{i}", "A1", "CP", datetime(2026, 3, 1, hour, 0), amount)
 
# --- ABSTRACTION: Rule is an abstract base class
assert raises(TypeError, Rule)                                   # cannot be instantiated
class Incomplete(Rule):
    pass
assert raises(TypeError, Incomplete)                             # a subclass must implement evaluate()
class Always(Rule):
    name = "ALWAYS"
    def evaluate(self, txn, window):
        return None
assert Always().evaluate(None, None) is None                     # a complete subclass works
 
# --- configuration validation
assert raises(InvalidRuleConfigError, StructuringRule, 0)
assert raises(InvalidRuleConfigError, StructuringRule, -5)
assert raises(InvalidRuleConfigError, StructuringRule, 1000, 1)  # min_count must be >= 2
for bad_ratio in [0, 1, -0.5, 1.5]:
    assert raises(InvalidRuleConfigError, NearThresholdRule, 1000, bad_ratio)
assert raises(InvalidRuleConfigError, NearThresholdRule, 0)
assert StructuringRule(1000).name == "STRUCTURING" and NearThresholdRule(1000).name == "NEAR_THRESHOLD"
 
# --- Alert
al = Alert("STRUCTURING", "A001", datetime(2026, 3, 1, 15, 45), 10_200_000, ["T001", "T002", "T003"])
assert str(al) == ("[STRUCTURING] A001 @ 2026-03-01 15:45 | total 10 200 000 XOF "
                   "| txns: T001, T002, T003")
assert al.to_dict() == {
    "rule_name": "STRUCTURING", "account_id": "A001", "timestamp": "2026-03-01T15:45:00",
                        "total": 10_200_000, "transaction_ids": ["T001", "T002", "T003"]}
ids = ["T1"]
al2 = Alert("X", "A", datetime(2026, 1, 1), 1, ids)
ids.append("T2")
# the alert keeps its own copy of the list
assert al2.transaction_ids == ["T1"]
 
# --- NearThresholdRule: ratio * threshold <= amount < threshold, ignores the window entirely
near = NearThresholdRule(T, 0.9)
w = TransactionWindow()
for amount, expected in [(9_500_000, True), (9_000_000, True), (8_999_999, False),
                         (10_000_000, False), (12_000_000, False), (1, False)]:
    assert (near.evaluate(mk(1, amount), w) is not None) is expected, amount
a = near.evaluate(mk(7, 9_500_000, hour=14), w)
assert isinstance(a, Alert) and a.rule_name == "NEAR_THRESHOLD" and a.account_id == "A1"
assert a.total == 9_500_000 and a.transaction_ids == ["R7"]
assert a.timestamp == datetime(2026, 3, 1, 14, 0)
assert w.count == 0                                              # this rule must not touch the window
 
# --- StructuringRule: window.count >= min_count AND window.total >= threshold
rule = StructuringRule(T, min_count=3)
w = TransactionWindow()
t1, t2, t3 = mk(1, 3_500_000, 9), mk(2, 3_400_000, 10), mk(3, 3_300_000, 11)
for t in (t1, t2):
    w.add(t)
    assert rule.evaluate(t, w) is None                           # not enough yet
w.add(t3)
alert = rule.evaluate(t3, w)
assert alert.rule_name == "STRUCTURING" and alert.account_id == "A1" and alert.total == 10_200_000
assert alert.transaction_ids == ["R1", "R2", "R3"] and alert.timestamp == t3.timestamp
assert w.count == 0 and w.total == 0                             # the window is cleared after an alert
 
# enough money but too few transactions -> no alert, window untouched
w2 = TransactionWindow()
u1, u2 = mk(4, 6_000_000), mk(5, 6_000_000)
w2.add(u1); w2.add(u2)
assert rule.evaluate(u2, w2) is None and w2.count == 2
 
# a total EXACTLY equal to the threshold counts
w3 = TransactionWindow()
for i, amt in enumerate([4_000_000, 3_000_000, 3_000_000], start=10):
    w3.add(mk(i, amt, hour=9 + i - 10))
assert rule.evaluate(mk(12, 3_000_000), w3).total == 10_000_000
 
# plenty of transactions but not enough money -> no alert
w4 = TransactionWindow()
for i in range(5):
    w4.add(mk(20 + i, 1_000_000))
assert rule.evaluate(mk(99, 1_000_000), w4) is None
print("Part 4 OK")