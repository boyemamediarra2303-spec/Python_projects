from abc import ABC, abstractmethod
from utils import format_xof
from exceptions import InvalidRuleConfigError
class Alert:
    def __init__(self, rule_name, account_id, timestamp, total, transaction_ids):
        self.rule_name = rule_name
        self.account_id= account_id
        self.timestamp = timestamp
        self.total= total
        self.transaction_ids= list(transaction_ids)

    def to_dict(self):
        return {"rule_name": self.rule_name,
                "account_id": self.account_id, 
                "timestamp": self.timestamp.isoformat(),
                "total": self.total,
                "transaction_ids": list(self.transaction_ids)
                }

    def __str__(self):
        # Format matching test_part4.py character-by-character using format_xof
        return f"[{self.rule_name}] {self.account_id} @ {self.timestamp.strftime('%Y-%m-%d %H:%M')} | total {format_xof(self.total)} | txns: {', '.join(self.transaction_ids)}"
class Rule(ABC):
    name = ""

    @abstractmethod
    def evaluate(self, txn, window):
        pass
class StructuringRule(Rule):
    name = "STRUCTURING"

    def __init__(self, threshold, min_count=3):
        if threshold <= 0 or min_count < 2:
           raise InvalidRuleConfigError("Threshold must be greater than 0 and min_count must be at least 2")
        self.threshold = threshold
        self.min_count = min_count

    def evaluate(self, txn, window):
        # If window meets count and total: capture ids & total -> window.clear() -> return Alert
        if window.count >= self.min_count and window.total >= self.threshold:
            transaction_ids = [t.transaction_id for t in window.transactions()]
            total =  window.total
            alert = Alert(self.name, txn.account_id, txn.timestamp, total, transaction_ids)
            window.clear()
            return alert
class NearThresholdRule(Rule):
    name = "NEAR_THRESHOLD"

    def __init__(self, threshold, ratio=0.9):
        if threshold <= 0 or not (0 < ratio < 1):
            raise InvalidRuleConfigError("Threshold must be positive and ratio must be between 0 and 1")
        self.threshold = threshold
        self.ratio = ratio

    def evaluate(self, txn, window):
        if self.ratio * self.threshold <= txn.amount < self.threshold:
            alert = Alert(self.name, txn.account_id, txn.timestamp, txn.amount, [txn.transaction_id])
            return alert
