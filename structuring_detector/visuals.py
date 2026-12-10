import os
import numpy as np
from matplotlib.figure import Figure
from exceptions import InsufficientDataError

def plot_account_timeline(transactions, account_id, threshold, alerts=None):
    acct_txns = sorted(t for t in transactions if t.account_id == account_id)
    if not acct_txns:
        raise InsufficientDataError(f"No transactions for {account_id}")
    times = [t.timestamp for t in acct_txns]
    amounts = [t.amount for t in acct_txns]
    fig = Figure(); ax = fig.subplots()
    ax.scatter(times, amounts, label="Transactions")
    ax.axhline(threshold, color="red", linestyle="--", label="Threshold")
    time_by_id = {t.transaction_id: t.timestamp for t in acct_txns}
    if alerts:
        for alert in alerts:
            if alert.account_id == account_id and alert.rule_name == "STRUCTURING":
                alert_times = [time_by_id[tid] for tid in alert.transaction_ids if tid in time_by_id]
                ax.axvspan(min(alert_times), max(alert_times), color="orange", alpha=0.25, label="Structuring window")
    ax.set_ylim(0, max(max(amounts), threshold) * 1.1)
    ax.set_title(f"Account {account_id} Timeline")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Amount (XOF)")
    ax.legend()
    return fig, ax

def plot_bunching_histogram(amounts, threshold, bins=40):
    ratios = np.asarray(amounts, dtype=float) / threshold
    fig = Figure()
    ax = fig.subplots()
    ax.hist(ratios, bins=bins, label="Transactions")
    ax.axvline(1.0, color="red", linestyle="--", label="Threshold")
    ax.axvspan(0.9, 1.0, color="orange", alpha=0.3, label="Near-threshold band")
    ax.set_title("Amount / Threshold Distribution")
    ax.set_xlabel("Amount / Threshold")
    ax.set_ylabel("Count")
    ax.legend()
    return fig, ax

def save_figure(fig, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    return fig.savefig(path)