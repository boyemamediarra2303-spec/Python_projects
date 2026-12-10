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
  python test_part10.py
  ```

## Visual Outputs

![Account A001 Timeline](docs/timeline_A001.png)
![Bunching Histogram](docs/bunching_histogram.png)

## Written Questions

### Q1
[Your 3–5 sentence answer comparing LinkedQueue O(1) vs list.pop(0) O(n) + your actual 200,000-dequeues timing numbers.]

### Q2
[Your 3–5 sentence answer on O(1) vs O(n) operations in TransactionWindow and the benefit of the running total.]

### Q3
[Your 3–5 sentence answer using an account from data/transactions.csv, e.g., A003, showing what breaks if reported transactions enter a window.]

### Q4
[Your 3–5 sentence answer explaining the `closed` parameter in pandas rolling windows and which account, e.g., A005, is missed by default.]

### Q5
[Your 3–5 sentence answer explaining why clearing the window vs. never clearing still flags the exact same set of accounts.]

### Q6
[Your 3–5 sentence answer explaining why `[9M, 10M)` vs `[10M, 11M)` is a cleaner baseline than all transactions, plus one real-world assumption it makes.]

### Q7
[Your 3–5 sentence answer explaining why n < 20 makes normal-approximation z-tests and p-values unreliable.]

### Q8
[Your 3–5 sentence answer naming two legitimate business activities that trigger StructuringRule and one concrete rule/data change to reduce false positives.]

### Q9
[Your 3–5 sentence answer explaining how an adversary could exploit clearing the window after an alert, plus a mitigation.]

### Q10
[Your 3–5 sentence answer explaining why Python sets `__hash__ = None` when `__eq__` is defined and why sets/dicts require them to stay consistent.]
