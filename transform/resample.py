# transform/resample.py
import pandas as pd

def to_monthly(returns: pd.DataFrame) -> pd.DataFrame:
    return (1 + returns).resample("M").prod() - 1


def to_yearly(returns: pd.DataFrame) -> pd.DataFrame:
    return (1 + returns).resample("Y").prod() - 1


