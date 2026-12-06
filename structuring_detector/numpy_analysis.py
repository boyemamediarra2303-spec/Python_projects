import numpy as np

def amount_ratios(amounts,threshold):
    amount_arr= np.array(amounts, dtype= np.float64)
    return amount_arr/threshold

def near_threshold_mask(amounts, threshold, ratio = 0.9):
    amount_arr= np.array(amounts, dtype= np.float64)
    bool_arr= (amount_arr >= ratio * threshold) & (amount_arr < threshold)
    return bool_arr

def bunching_counts(amounts, threshold, width= 0.1):
    amount_arr = np.array(amounts,dtype=np.float64)
    below_band= (amount_arr >= (1 - width) * threshold) & (amount_arr < threshold)
    above_band= (amount_arr >= threshold) & (amount_arr < (1 + width) * threshold)
    n_below= int(np.count_nonzero(below_band))
    n_above= int(np.count_nonzero(above_band))
    return n_below, n_above

def split_amount(total, n_parts, threshold, rng):
    if n_parts < 1 or threshold <= 1:
        raise ValueError("Invalid n_parts or threshold")
    if total < n_parts or total > n_parts * (threshold - 1):
        raise ValueError("Total cannot be split into valid parts")
    arr= np.ones(n_parts, dtype=np.int64)
    remaining = total - n_parts
    while remaining > 0:
        i = rng.integers(0, n_parts)
        space = (threshold - 1) - arr[i]
        if space > 0:
            add = rng.integers(1, min(remaining, space) + 1)
            arr[i] += add
            remaining -= add
    return arr
    
