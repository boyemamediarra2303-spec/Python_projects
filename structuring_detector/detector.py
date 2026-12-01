from rules import StructuringRule, NearThresholdRule
from structures import Stack, TransactionWindow
from exceptions import DuplicateTransactionError
class StructuringDetector:
    def __init__(self, threshold=10_000_000, window_hours=24, rules=None):
        # Store threshold, window_hours
        self.threshold = threshold
        self.window_hours = window_hours
        if rules is None:
            self.rules = [StructuringRule(threshold, 3), NearThresholdRule(threshold, 0.9)]
        else:
            self.rules= list(rules)
        self.reset()

    def reset(self):
        self.alerts = []
        self.alert_stack = Stack()
        self.reported_count = 0
        self.processed_count = 0

    def process(self, transactions):
        self.reset()
        if len(transactions) != len({t.transaction_id for t in transactions}):
            raise DuplicateTransactionError("Duplicate transaction IDs found in input")
        sorted_txns = sorted(transactions)
        windows = {}
        for txn in sorted_txns:
            self.processed_count += 1
            if txn.amount >= self.threshold:
                self.reported_count +=1
                continue
            if txn.account_id not in windows:
                windows[txn.account_id] = TransactionWindow()
            window = windows[txn.account_id]
            window.expire(txn.timestamp, self.window_hours)
            window.add(txn)
            for rule in self.rules:
                alert = rule.evaluate(txn, window)
                if alert is not None:
                    self.alerts.append(alert)
                    self.alert_stack.push(alert)
        
        return list(self.alerts)

    def next_alert_for_review(self):
        return self.alert_stack.pop()

