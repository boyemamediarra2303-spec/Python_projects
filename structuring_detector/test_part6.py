import datetime
import os
import tempfile
import pandas as pd
from check import raises
from exceptions import DataFormatError
from detector import StructuringDetector
from ingest import load_transactions
from rules import StructuringRule
from pandas_analysis import (load_transactions_df, daily_totals,
                             rolling_structuring_accounts, account_summary)
 
T = 10_000_000
 
# --- loading and cleaning
df = load_transactions_df("data/transactions.csv")
assert df.shape == (23, 5)
assert list(df.columns) == ["transaction_id", "account_id", "counterparty", "timestamp", "amount"]
assert pd.api.types.is_datetime64_any_dtype(df["timestamp"])      # real datetimes, not strings
assert df["amount"].dtype == "float64"
assert df["timestamp"].is_monotonic_increasing
assert df.iloc[0]["transaction_id"] == "T001" and df.iloc[-1]["transaction_id"] == "T023"
assert df["amount"].sum() == 130_099_999.0
 
# the loader sorts by (timestamp, transaction_id) even when the file is shuffled
with open("data/transactions.csv", encoding="utf-8") as f:
    lines = f.read().splitlines()
shuffled = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
shuffled.write("\n".join([lines[0]] + list(reversed(lines[1:]))) + "\n"); shuffled.close()
assert load_transactions_df(shuffled.name)["transaction_id"].tolist() == df["transaction_id"].tolist()
os.remove(shuffled.name)
missing = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
missing.write("transaction_id,account_id,timestamp\nT1,A1,2026-03-01 09:00:00\n"); missing.close()
assert raises(DataFormatError, load_transactions_df, missing.name)
os.remove(missing.name)
 
# --- groupby: total per account per calendar day (a Series with a MultiIndex)
dt = daily_totals(df)
assert dt.name == "total" and isinstance(dt.index, pd.MultiIndex)
assert len(dt) == 12
assert dt[("A001", datetime.date(2026, 3, 1))] == 11_200_000.0
assert dt[("A003", datetime.date(2026, 3, 2))] == 22_000_000.0
assert dt[("A004", datetime.date(2026, 3, 3))] == 8_000_000.0
assert dt[("A004", datetime.date(2026, 3, 4))] == 4_000_000.0
assert dt.groupby(level="account_id").sum()["A006"] == 27_499_999.0
 
# --- rolling time windows: an independent second implementation of the sliding window
#     (hint: `closed` matters. One account in this dataset is only caught
#      when the window edges are inclusive.)
assert rolling_structuring_accounts(df, T) == {"A001", "A005", "A007"}
assert rolling_structuring_accounts(df, T, window_hours=12) == {"A001", "A007"}
assert rolling_structuring_accounts(df, T, window_hours=48) == {"A001", "A004", "A005", "A007"}
assert rolling_structuring_accounts(df, T, min_count=2) == {"A001", "A005", "A007", "A009"}
# empty frame -> empty set
assert rolling_structuring_accounts(df.iloc[0:0], T) == set()
 
# --- CROSS-VALIDATION: your linked-queue detector and pandas must agree on which accounts get flagged
txns = load_transactions("data/transactions.csv")
for hours in (6, 12, 24, 48, 72):
    for min_count in (2, 3, 4):
        queue_flagged = {a.account_id for a in StructuringDetector(
            window_hours=hours, rules=[StructuringRule(T, min_count)]).process(txns)}
        pandas_flagged = rolling_structuring_accounts(df, T, hours, min_count)
        assert queue_flagged == pandas_flagged, (hours, min_count)
 
# --- merge counts and aggregates into one report table
alerts = StructuringDetector().process(txns)
s = account_summary(df, alerts)
assert list(s.columns) == ["txn_count", "total_amount", "max_amount", "alert_count"]
assert s.index.tolist() == ["A007", "A006", "A003", "A004", "A009", "A001", "A005", "A002"]
assert s.loc["A007", "alert_count"] == 4 and s.loc["A001", "alert_count"] == 1
assert s.loc["A002", "alert_count"] == 0
assert s.loc["A006", "total_amount"] == 27_499_999.0 and s.loc["A003", "max_amount"] == 12_000_000.0
assert s.loc["A001", "txn_count"] == 4
assert pd.api.types.is_integer_dtype(s["txn_count"]) and pd.api.types.is_integer_dtype(s["alert_count"])
assert not s.isna().any().any()
assert s["alert_count"].sum() == len(alerts)
s0 = account_summary(df, [])
assert (s0["alert_count"] == 0).all() and pd.api.types.is_integer_dtype(s0["alert_count"])
print("Part 6 OK")