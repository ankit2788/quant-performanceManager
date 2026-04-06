# transform/drawdown.py

import numpy as np
import pandas as pd


def cumulative_returns(returns: pd.Series, start: float = 1.0) -> pd.Series:
    return start * (1 + returns).cumprod()


def drawdown_series(returns: pd.Series) -> pd.Series:
    """
    Compute rolling drawdown series from non-cumulative returns.
    """
    cumulative = cumulative_returns(returns)
    running_max = cumulative.cummax()
    underwater = cumulative / running_max - 1.0
    return underwater


def drawdown_period(returns: pd.Series):
    """
    Returns the start and end dates (index) of the maximum drawdown period.
    Returns
    -------
    tuple
        (start, end, min_drawdown) where start is the point where the drawdown begins,
        end is where the drawdown bottoms, and min_drawdown is the drawdown value.
        If returns is empty or no drawdown found, returns (None, None, np.nan).
    """
    if len(returns) == 0:
        return None, None, np.nan

    cumulative = cumulative_returns(returns)
    running_max = cumulative.cummax()
    underwater = cumulative / running_max - 1.0

    min_dd = underwater.min()
    end = underwater.idxmin()
    if min_dd == 0 or np.isnan(min_dd):
        return None, None, min_dd

    # Find start: the last time the running_max was achieved before the drawdown minimum
    max_mask = (cumulative == running_max)
    try:
        candidates = underwater.loc[:end].index[max_mask.loc[:end]]
        start = candidates[-1] if len(candidates) > 0 else None
    except Exception:
        start = None

    return start, end, min_dd