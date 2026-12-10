import numpy as np
from check import raises
from exceptions import InsufficientDataError
from statistical_tests import bunching_test
 
T = 10_000_000
clean = np.linspace(0.5 * T, 1.5 * T, 2000)                       # perfectly smooth: no bunching
# 80 extra amounts just under the threshold
bunched = np.concatenate([clean, np.linspace(0.9 * T, 0.999 * T, 80)])
 
# --- one-sided test: is the share of "just below" amounts larger than the 50%
#     we'd expect if nobody games the limit?
r = bunching_test(clean, T)
assert set(r) == {"n_below", "n_above", "share_below", "z_stat", "p_value"}
assert (r["n_below"], r["n_above"]) == (200, 200)
assert abs(r["share_below"] - 0.5) < 1e-12
# smooth data: no evidence of bunching
assert r["p_value"] > 0.05
assert isinstance(r["p_value"], float) and isinstance(r["z_stat"], float)
 
b = bunching_test(bunched, T)
assert (b["n_below"], b["n_above"]) == (280, 200)
assert abs(b["share_below"] - 280 / 480) < 1e-12
assert b["z_stat"] > 3 and b["p_value"] < 0.001                    # strong evidence of bunching
 
# the alternative hypothesis is a parameter: for a positive z, two-sided p = 2 x one-sided p
two = bunching_test(bunched, T, alternative="two-sided")
assert np.isclose(two["p_value"], 2 * b["p_value"], rtol=1e-6)
 
# direction matters: extra mass just ABOVE the threshold is not evidence of structuring
above_heavy = np.concatenate([clean, np.linspace(T, 1.099 * T, 80)])
assert bunching_test(above_heavy, T)["p_value"] > 0.5
 
# a z-test on a handful of observations is meaningless -> refuse (fewer than 20 near the threshold)
assert raises(InsufficientDataError, bunching_test, np.linspace(0.5 * T, 1.5 * T, 5), T)
assert raises(InsufficientDataError, bunching_test, [], T)
print("Part 8 OK")
 
# --- STRETCH: a linear trend of alerts per day with statsmodels OLS
from statistical_tests import alert_trend
tr = alert_trend([2, 3, 3, 4, 5, 5, 6, 7, 8, 8])
assert round(tr["slope"], 4) == 0.697 and round(tr["intercept"], 4) == 1.9636
assert round(tr["r_squared"], 4) == 0.9798 and tr["p_value"] < 0.001