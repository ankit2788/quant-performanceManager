import pandas as pd


def validate_prices(prices: pd.DataFrame):

    if not isinstance(prices, pd.DataFrame):
        raise TypeError("Prices must be a pandas DataFrame")

    if prices.isnull().all().all():
        raise ValueError("Prices contain only NaNs")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Index must be DatetimeIndex")


def validate_returns(returns: pd.DataFrame):

    if returns.isnull().any().any():
        raise ValueError("Returns contain NaN values")


