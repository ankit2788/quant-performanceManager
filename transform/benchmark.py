# transform/benchmark.py
import pandas as pd

def align_with_benchmark(
    portfolio_returns: pd.DataFrame,
    benchmark_returns: pd.Series
):
    combined = portfolio_returns.join(
        benchmark_returns.rename("benchmark"),
        how="inner"
    )

    return combined.dropna()
