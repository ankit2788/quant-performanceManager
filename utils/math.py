# utils/math.py

import numpy as np


def annualize_return(mean_return: float, periods: int = 252):
    return mean_return * periods


def annualize_vol(std: float, periods: int = 252):
    return std * np.sqrt(periods)


def safe_divide(a, b):
    return a / b if b != 0 else np.nan
