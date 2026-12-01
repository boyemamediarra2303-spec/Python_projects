from check import raises
from exceptions import DuplicateTransactionError, EmptyStackError
from ingest import load_transactions
from detector import StructuringDetector
from rules import NearThresholdRule, StructuringRule
 
txns = load_transactions("data/transactions.csv")
# defaults: threshold 10_000_000, 24h window, both rules (structuring first)
det = StructuringDetector()
alerts = det.process(txns)
 
# --- the full expected output, in the order the alerts are raised
expected = [
    ("STRUCTURING",    "A001", ["T001", "T002", "T003"], 10_200_000),
    ("STRUCTURING",    "A005", ["T013", "T014", "T015"], 10_000_000),
    ("NEAR_THRESHOLD", "A006", ["T016"],                  9_500_000),
    ("NEAR_THRESHOLD", "A006", ["T017"],                  9_000_000),
    ("NEAR_THRESHOLD", "A007", ["T019"],                  9_200_000),
    ("NEAR_THRESHOLD", "A007", ["T020"],                  9_300_000),
    ("STRUCTURING",    "A007", ["T019", "T020", "T021"], 27_900_000),
    ("NEAR_THRESHOLD", "A007", ["T021"],                  9_400_000),
]
assert [(a.rule_name, a.account_id, a.transaction_ids, a.total) for a in alerts] == expected
assert det.alerts == alerts
# T008 (12M) and T009 (exactly 10M) are "reported"
assert det.processed_count == 23 and det.reported_count == 2
assert {a.account_id for a in alerts} == {"A001", "A005", "A006", "A007"}
# why the other accounts are absent: A002 (7.5M in total), A003 (reported, not split),
# A004 (the first transaction expires), A009 (only 2 transactions)
 
# --- the input list is never modified, and input order does not matter
assert [t.transaction_id for t in txns] == [f"T{i:03d}" for i in range(1, 24)]
assert [str(a) for a in StructuringDetector().process(list(reversed(txns)))] == [str(a) for a in alerts]
 
# --- process() always starts from a clean state
again = StructuringDetector()
again.process(txns)
again.process(txns)
assert len(again.alerts) == 8 and again.processed_count == 23
 
# --- the alert STACK: most recent alert is reviewed first (LIFO)
review = []
while True:
    try:
        review.append(det.next_alert_for_review())
    except EmptyStackError:
        break
assert [(a.rule_name, a.account_id, a.transaction_ids[-1]) for a in review] == [
    ("NEAR_THRESHOLD", "A007", "T021"), ("STRUCTURING", "A007", "T021"),
    ("NEAR_THRESHOLD", "A007", "T020"), ("NEAR_THRESHOLD", "A007", "T019"),
    ("NEAR_THRESHOLD", "A006", "T017"), ("NEAR_THRESHOLD", "A006", "T016"),
    ("STRUCTURING", "A005", "T015"),    ("STRUCTURING", "A001", "T003"),
]
assert raises(EmptyStackError, det.next_alert_for_review)
# reviewing does not erase the alert history
assert len(det.alerts) == 8
 
# --- duplicate transaction ids are rejected before anything is processed
assert raises(DuplicateTransactionError, StructuringDetector().process, txns + [txns[0]])
 
# --- PARAMETER SENSITIVITY: change the window and watch the alerts move
d12 = StructuringDetector(window_hours=12)
a12 = d12.process(txns)
assert len(a12) == 7
# A005 needed 24h
assert {a.account_id for a in a12 if a.rule_name == "STRUCTURING"} == {"A001", "A007"}
d48 = StructuringDetector(window_hours=48)
a48 = d48.process(txns)
assert len(a48) == 9
# A004 now caught
assert {a.account_id for a in a48 if a.rule_name == "STRUCTURING"} == {"A001", "A004", "A005", "A007"}
 
# --- the detector's threshold flows into its default rules
low = StructuringDetector(threshold=5_000_000)
low_alerts = low.process(txns)
assert low.reported_count == 10
assert [(a.rule_name, a.account_id) for a in low_alerts] == [
    ("STRUCTURING", "A001"), ("STRUCTURING", "A002"), ("STRUCTURING", "A005")]
 
# --- POLYMORPHISM: inject your own list of rules; the detector never asks what kind they are
only_95 = StructuringDetector(rules=[NearThresholdRule(10_000_000, 0.95)])
assert [a.transaction_ids for a in only_95.process(txns)] == [["T016"]]
only_50 = StructuringDetector(rules=[NearThresholdRule(10_000_000, 0.5)])
assert len(only_50.process(txns)) == 8 and {a.rule_name for a in only_50.alerts} == {"NEAR_THRESHOLD"}
two = StructuringDetector(rules=[StructuringRule(10_000_000, min_count=2)])
assert [(a.account_id, a.transaction_ids) for a in two.process(txns)] == [
    ("A001", ["T001", "T002", "T003"]), ("A005", ["T013", "T014", "T015"]),
    ("A007", ["T019", "T020"]),         ("A009", ["T022", "T023"]),
]
assert StructuringDetector(rules=[]).process(txns) == [] and StructuringDetector().process([]) == []
print("Part 5 OK")