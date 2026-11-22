import os
import tempfile
from check import raises
from exceptions import DataFormatError, InvalidTransactionError
from ingest import load_transactions
from utils import group_by_account, shared_counterparties, top_accounts_by_volume
 
HEADER = "transaction_id,account_id,counterparty,timestamp,amount\n"
 
def write_tmp(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    f.write(text)
    f.close()
    return f.name
 
# --- load_transactions: file I/O + csv module -> list of Transaction objects
txns = load_transactions("data/transactions.csv")
assert len(txns) == 23
assert txns[0].transaction_id == "T001" and txns[0].amount == 3_500_000.0
assert txns[-1].transaction_id == "T023" and txns[-1].account_id == "A009"
 
# --- error handling on bad files
# not swallowed or wrapped
assert raises(FileNotFoundError, load_transactions, "does_not_exist.csv")
no_amount_header = "transaction_id,account_id,counterparty,timestamp\n"
missing_col = write_tmp(no_amount_header + "T1,A1,CP,2026-03-01 09:00:00\n")
assert raises(DataFormatError, load_transactions, missing_col)
bad_amount = write_tmp(HEADER + "T1,A1,CP,2026-03-01 09:00:00,5000\nT2,A1,CP,2026-03-01 10:00:00,abc\n")
try:
    load_transactions(bad_amount)
    assert False, "should have raised"
except InvalidTransactionError as e:
    # tell the user WHICH row failed
    assert "row 2" in str(e)
negative = write_tmp(HEADER + "T1,A1,CP,2026-03-01 09:00:00,-50\n")
try:
    load_transactions(negative)
    assert False, "should have raised"
except InvalidTransactionError as e:
    assert "row 1" in str(e)
header_only = write_tmp(HEADER)
# empty file is valid, not an error
assert load_transactions(header_only) == []
for p in (missing_col, bad_amount, negative, header_only):
    os.remove(p)
 
# --- DICTIONARIES: group_by_account keeps input order inside each group
groups = group_by_account(txns)
assert len(groups) == 8
assert set(groups) == {"A001", "A002", "A003", "A004", "A005", "A006", "A007", "A009"}
assert [t.transaction_id for t in groups["A001"]] == ["T001", "T002", "T003", "T004"]
assert len(groups["A003"]) == 2 and len(groups["A009"]) == 2
assert group_by_account([]) == {}
 
# --- SETS: shared_counterparties
assert shared_counterparties(groups["A001"], groups["A004"]) == {"CP-ALPHA", "CP-BETA"}
assert shared_counterparties(groups["A001"], groups["A002"]) == set()
assert shared_counterparties(groups["A002"], groups["A005"]) == {"CP-GAMMA", "CP-DELTA"}
assert shared_counterparties(groups["A001"], []) == set()
 
# --- SORTING with a key function: biggest accounts by total volume (ties broken by account id)
assert top_accounts_by_volume(groups, 3) == [
    ("A007", 27_900_000.0), ("A006", 27_499_999.0), ("A003", 22_000_000.0)]
# A004/A009 tie at 12M
assert [acc for acc, _ in top_accounts_by_volume(groups, 5)] == ["A007", "A006", "A003", "A004", "A009"]
assert len(top_accounts_by_volume(groups, 100)) == 8
assert top_accounts_by_volume({}, 3) == []
print("Part 2 OK")