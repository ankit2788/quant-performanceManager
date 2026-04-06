# transform/returns.py

import pandas as pd
import numpy as np


def compute_returns(
    prices: pd.DataFrame,
    return_type: str = "log"
) -> pd.DataFrame:

    if return_type == "log":
        returns = np.log(prices / prices.shift(1))
    else:
        returns = prices.pct_change()

    return returns.dropna()


