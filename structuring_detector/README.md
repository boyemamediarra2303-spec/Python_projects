# Structuring Detection Engine

A compliance analytics engine built in Python to detect structuring ("smurfing") and near-threshold transaction patterns using custom data structures, pandas, NumPy, statsmodels, and Matplotlib.

## Installation & Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate      # macOS / Linux
   venv\Scripts\activate         # Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

* **Run the interactive CLI:**
  ```bash
  python main.py
  ```
* **Run the test suite:**
  ```bash
  python test_part0.py
  # ... through ...
  python test_part11.py
  ```

## Visual Outputs

![Account A001 Timeline](docs/timeline_A001.png)
![Bunching Histogram](docs/bunching_histogram.png)

## Written Questions

### Q1
LinkedQueue: 0.1002s | list.pop(0): 12.3320s
In my `LinkedQueue` implementation, `enqueue`, `dequeue`, and `peek` all run in O(1) constant time because `head` and `tail` pointers allow direct access to both ends without traversing the chain. By contrast, calling `list.pop(0)` on a plain Python list removes the first item and shifts every remaining element one slot left in memory, making each dequeue O(n) and a sequence of n dequeues O(n²). Benchmarking 200,000 dequeues on my machine confirmed this difference: `LinkedQueue` finished in 0.1002s, whereas `list.pop(0)` took 12.3320s (over 120 times longer).

### Q2

In TransactionWindow, add(), total, count, and clear() run in O(1) time. transactions() takes O(n) time because it copies the entire queue, while expire() takes O(k) time based on the number of removed items. Keeping a running self._total avoids looping through the queue every time a new transaction arrives.

### Q3

In detector.py, any transaction with txn.amount >= self.threshold is skipped with continue so it never enters the window. For example, account A003 has T008 (12M) and T009 (10M), which would push the window total to 22M and cause a false STRUCTURING alert as soon as a third transfer arrived (or immediately when min_count=2). Since transactions at or above 10M are already reported to authorities automatically, the detector ignores them to prevent duplicate alerts.

### Q4

In pandas_analysis.py, the rolling window uses closed="both" so both time boundaries are included. By default, pandas uses closed="right", which drops the oldest timestamp and misses boundary events. Without closed="both", account A005 would be missed because its three transfers (T013 to T015) span exactly 24 hours from 2026-03-05 08:00 to 2026-03-06 08:00.

### Q5

StructuringRule clears the window after an alert fires, whereas a pandas rolling window never resets. Clearing only prevents repeat alerts for the same account after the first breach. Because rolling_structuring_accounts simply returns the set of accounts that crossed the threshold at least once, both approaches flag the exact same accounts.

### Q6

Comparing transactions in [9M, 10M) against [10M, 11M) isolates similar-sized transfers right around the reporting threshold instead of comparing them to thousands of small everyday payments. This test assumes that normal transaction amounts vary smoothly across the 10M boundary. In reality, people naturally choose round numbers like 10,000,000 XOF, which can create natural spikes even without structuring.

### Q7

proportions_ztest relies on a normal bell-curve approximation that breaks down on small samples. When there are fewer than 20 observations, a single transaction shifts the proportion by more than 5%, making the z-score and p-value unstable. Requiring at least 20 observations ensures the statistical test has enough data to be reliable.

### Q8

Legitimate activity can trigger false alerts, such as paying a supplier in three split installments or sending batch payouts to workers under mobile money transfer limits. One effective fix is to group transactions by (account_id, counterparty) rather than account_id alone. You can also compare the window total against each account's normal monthly volume to filter out routine business activity.

### Q9

A user who knows the rule can send three small transfers totaling 10M to trigger one alert and wipe their window back to zero, then immediately send two transfers of 4.9M (9.8M total) without triggering another alert. To close this loophole, the system should not clear the window to zero after firing. Instead, the window should keep sliding normally while a cooldown timer prevents duplicate alerts on the same transactions.

### Q10

When you define __eq__ on Transaction to compare transaction_id, Python automatically sets __hash__ = None and makes instances unhashable. Sets and dictionaries require any two equal objects (a == b) to produce the exact same hash value. Defining __hash__ using self._transaction_id keeps equality and hashing consistent so Transaction objects work safely inside sets and dictionaries.