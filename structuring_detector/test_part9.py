import os
import tempfile
import matplotlib
matplotlib.use("Agg")                         # draw to memory: no window pops up during tests
import matplotlib.pyplot as plt
import numpy as np
from check import raises
from exceptions import InsufficientDataError
from ingest import load_transactions
from detector import StructuringDetector
from visuals import plot_account_timeline, plot_bunching_histogram, save_figure
 
T = 10_000_000
txns = load_transactions("data/transactions.csv")
alerts = StructuringDetector().process(txns)
 
# --- timeline of one account: points, the threshold line, and the flagged window
fig, ax = plot_account_timeline(txns, "A001", T, alerts)
assert isinstance(fig, matplotlib.figure.Figure) and isinstance(ax, matplotlib.axes.Axes)
assert "A001" in ax.get_title()
assert ax.get_xlabel() != "" and ax.get_ylabel() != ""
# a horizontal line drawn at the threshold
assert any(np.allclose(line.get_ydata(), T) for line in ax.lines)
assert ax.collections[0].get_offsets().shape[0] == 4                   # one point per A001 transaction
# a shaded span marks the structuring window
assert len(ax.patches) >= 1
# the threshold line is inside the visible area
assert ax.get_ylim()[1] >= T
plt.close(fig)
 
# A002 has no alert -> nothing shaded
fig, ax = plot_account_timeline(txns, "A002", T, alerts)
assert ax.collections[0].get_offsets().shape[0] == 3 and len(ax.patches) == 0
plt.close(fig)
 
# only NEAR_THRESHOLD alerts -> nothing shaded
fig, ax = plot_account_timeline(txns, "A006", T, alerts)
assert ax.collections[0].get_offsets().shape[0] == 3 and len(ax.patches) == 0
plt.close(fig)
 
assert raises(InsufficientDataError, plot_account_timeline, txns, "NOPE", T, alerts)
# no leaked figures: nothing left open, nothing created before the error
assert plt.get_fignums() == []
 
# --- histogram of amount / threshold: the "bunching" picture
amounts = [t.amount for t in txns]
fig, ax = plot_bunching_histogram(amounts, T, bins=20)
assert any(np.allclose(line.get_xdata(), 1.0) for line in ax.lines)    # vertical line at ratio 1.0
# the bars (plus the highlighted band)
assert len(ax.patches) >= 20
assert ax.get_title() != "" and ax.get_xlabel() != "" and ax.get_ylabel() != ""
plt.close(fig)
 
# --- saving: creates missing folders, writes a real PNG
with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "nested", "chart.png")                 # 'nested' does not exist yet
    fig, ax = plot_bunching_histogram(amounts, T)
    save_figure(fig, path)
    plt.close(fig)
    assert os.path.exists(path) and os.path.getsize(path) > 1000
    with open(path, "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n"                       # the PNG signature
assert plt.get_fignums() == []
print("Part 9 OK")