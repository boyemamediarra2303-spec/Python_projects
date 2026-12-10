import numpy as np
import statsmodels.api as sm
from statsmodels.stats.proportion import proportions_ztest
from exceptions import InsufficientDataError
from numpy_analysis import bunching_counts

def bunching_test(amounts, threshold, width=0.1, alternative='larger'):
    n_below, n_above = bunching_counts(amounts, threshold, width)
    total_near = n_below + n_above
    if total_near < 20:
        raise InsufficientDataError(f"Need at least 20 observations near threshold, got {total_near}")
    z_stat, p_value = proportions_ztest(n_below, total_near, value=0.5, alternative=alternative)
    return {
        "n_below": n_below,
        "n_above": n_above,
        "share_below": float(n_below / total_near),
        "z_stat": float(z_stat),
        "p_value": float(p_value),
    }
def alert_trend(daily_counts):
    y = np.asarray(daily_counts, dtype=float)
    if len(y) < 3:
        raise InsufficientDataError(
            f"Need at least 3 daily observations to compute trend, got {len(y)}"
        )

    x = np.arange(len(y))
    X = sm.add_constant(x)
    res = sm.OLS(y, X).fit()

    return {
        "intercept": float(res.params[0]),
        "slope": float(res.params[1]),
        "r_squared": float(res.rsquared),
        "p_value": float(res.pvalues[1]),
    }