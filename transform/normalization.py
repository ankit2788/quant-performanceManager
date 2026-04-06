# transform/normalization.py

import pandas as pd
from typing import Optional


def normalize_prices(
    prices: pd.DataFrame,
    base: float = 100.0,
    start_date: Optional[pd.Timestamp] = None
) -> pd.DataFrame:
    """
    Normalize price series to a base value.

    Parameters
    ----------
    prices : pd.DataFrame
        Price series.
    base : float
        Starting normalization value.
    start_date : pd.Timestamp, optional
        If provided, normalization begins from this date.

    Returns
    -------
    pd.DataFrame
    """

    prices = prices.sort_index().copy()

    if start_date is not None:
        prices = prices.loc[prices.index >= start_date]

        if prices.empty:
            raise ValueError("No data available after start_date.")

    first_vals = prices.ffill().iloc[0]

    normalized = prices.divide(first_vals) * base

    return normalized
