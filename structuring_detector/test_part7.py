from datetime import datetime, timedelta
import numpy as np
from check import raises
from detector import StructuringDetector
from transaction import Transaction
from numpy_analysis import amount_ratios, near_threshold_mask, bunching_counts, split_amount
 
T = 10_000_000
 
# --- vectorised arithmetic: no Python for-loops allowed in the first three functions
r = amount_ratios([5_000_000, 10_000_000, 12_500_000], T)
assert isinstance(r, np.ndarray) and r.dtype == np.float64
assert np.allclose(r, [0.5, 1.0, 1.25])
original = np.array([1.0, 2.0])
amount_ratios(original, 4)
assert np.array_equal(original, [1.0, 2.0])                       # the input array is not modified
 
mask = near_threshold_mask([9_500_000, 9_000_000, 8_999_999, 10_000_000, 12_000_000, 5_000_000], T)
assert isinstance(mask, np.ndarray) and mask.dtype == bool
assert mask.tolist() == [True, True, False, False, False, False]
assert near_threshold_mask([9_500_000, 9_000_000], T, ratio=0.95).tolist() == [True, False]
assert near_threshold_mask([], T).tolist() == []
 
# the vectorised version must agree with a plain Python loop on 10,000 random amounts
rng = np.random.default_rng(123)
amounts = rng.uniform(0, 2 * T, 10_000)
assert near_threshold_mask(amounts, T).tolist() == [0.9 * T <= a < T for a in amounts]
 
# --- bunching_counts: how many amounts sit just BELOW vs just ABOVE the threshold
#     below band = [(1-width)*T, T)     above band = [T, (1+width)*T)
edges = [9_000_000, 9_999_999, 10_000_000, 10_999_999, 11_000_001, 8_999_999]
assert bunching_counts(edges, T) == (2, 2)
assert bunching_counts([], T) == (0, 0)
# narrower band: only 9.9M qualifies
assert bunching_counts([9_500_000, 9_900_000], T, width=0.01) == (1, 0)
clean = np.linspace(0.5 * T, 1.5 * T, 2000)
bunched = np.concatenate([clean, np.linspace(0.9 * T, 0.999 * T, 80)])
assert bunching_counts(clean, T) == (200, 200)
assert bunching_counts(bunched, T) == (280, 200)
below, above = bunching_counts(clean, T)
# plain ints, not numpy scalars
assert isinstance(below, int) and isinstance(above, int)
 
# --- random generation with a seeded Generator: synthetic "attack" splits to test the detector
for seed in range(100):
    parts = split_amount(10_200_000, 3, T, np.random.default_rng(seed))
    assert len(parts) == 3 and parts.sum() == 10_200_000
    assert parts.min() >= 1 and parts.max() < T and parts.dtype.kind == "i"
assert np.array_equal(split_amount(10_200_000, 3, T, np.random.default_rng(5)),
                      # same seed, same result
                      split_amount(10_200_000, 3, T, np.random.default_rng(5)))
assert len({tuple(split_amount(10_200_000, 3, T, np.random.default_rng(s))) for s in range(100)}) > 20
# only one valid answer
assert split_amount(3 * (T - 1), 3, T, np.random.default_rng(1)).tolist() == [T - 1] * 3
assert len(split_amount(50_000_000, 6, T, np.random.default_rng(2))) == 6
# impossible: part would reach T
assert raises(ValueError, split_amount, 3 * T, 3, T, np.random.default_rng(0))
# impossible: parts must be >= 1
assert raises(ValueError, split_amount, 2, 3, T, np.random.default_rng(0))
assert raises(ValueError, split_amount, 100, 0, T, np.random.default_rng(0))
 
# --- INTEGRATION: every simulated attack must be caught by the full detector
#     (note the int(p): a numpy int64 is not a Python int.
#      Find out why that matters to your Transaction class.)
for seed in range(100):
    parts = split_amount(10_200_000, 3, T, np.random.default_rng(seed))
    start = datetime(2026, 6, 1, 9, 0)
    sim = [Transaction(f"S{i}", "SIM", "CP-SIM", start + timedelta(hours=i), int(p))
           for i, p in enumerate(parts)]
    found = [a for a in StructuringDetector().process(sim) if a.rule_name == "STRUCTURING"]
    assert len(found) == 1 and found[0].total == 10_200_000, seed
print("Part 7 OK")