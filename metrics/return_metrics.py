# metrics/return_metrics.py

import numpy as np
import pandas as pd
from typing import Literal, Optional


from ..core.base import BaseMetric
from ..core.registry import MetricRegistry


class Investment_100(BaseMetric):
    name = "invested_100"
    requires_benchmark = False 
    def compute(self, returns, benchmark, context, **kwargs):
        if context.return_type.lower() == "log" :
            return 100*np.exp(returns.cumsum())[-1]
        else:
            return (1 + returns).prod() - 1


class TotalReturn(BaseMetric):
    name = "total_return"

    def compute(self, returns, benchmark, context, **kwargs):
        if context.return_type.lower() == 'log':
            total_log = returns.sum()
            return np.exp(total_log) - 1
        else:  # simple
            return (1 + returns).prod() - 1



class CAGR(BaseMetric):
    name = "cagr"

    def compute(self, returns, benchmark, context, **kwargs):
        total_periods = len(returns)
        if total_periods == 0:
            return np.nan

        if context.return_type.lower() == 'log':
            cumulative = np.exp(returns.sum())
        else:  # simple
            cumulative = (1 + returns).prod()

        years = total_periods / context.ann_factor
        if years == 0:
            return np.nan

        return cumulative ** (1 / years) - 1



class AnnualizedReturn(BaseMetric):
    name = "ann_return"

    def compute(self, returns, benchmark, context, **kwargs):
        return returns.mean() * context.ann_factor


class GeometricMean(BaseMetric):
    name = "geo_mean"

    def compute(self, returns, benchmark, context, **kwargs):
        if len(returns) == 0:
            return np.nan
        if context.return_type.lower() == 'log':
            return np.exp(returns.mean()) - 1
        else:  # simple
            return (1 + returns).prod() ** (1 / len(returns)) - 1

    def compute(self, returns, benchmark, context, **kwargs):
        return (1 + returns).prod() ** (1 / len(returns)) - 1



def compute_periodic_returns(
    df: pd.DataFrame,
    priceCol: str, 
    freq: Literal[
        "W",
        "M",
        "Q",
        "Q-MAR",
        "Y",
        "A-MAR"
    ] = "M",
    return_type: Literal["simple", "log"] = "simple",
    output: Literal["wide", "long"] = "wide",
    period_label: Optional[str] = None
):
    """
    Compute periodic returns (weekly, monthly, quarterly, annual)
    from daily price data.

    Parameters
    ----------
    df : pd.DataFrame
        Daily price data.
    freq : {"W","M","Q","Q-MAR","Y","A-MAR"}, default "M"
        Resampling frequency:
        - W       : Weekly
        - M       : Monthly
        - Q       : Calendar quarter-end
        - Q-MAR   : Fiscal quarter-end (India)
        - Y       : Calendar year-end
        - A-MAR   : Fiscal year-end (India)
    return_type : {"simple","log"}, default "simple"
        Return calculation method.
    output : {"wide","long"}, default "wide"
        - wide : Period matrix (Year x Period)
        - long : Tidy format (Year, Period, Return)
    period_label : str, optional
        Custom label for period column (e.g. "Month", "Quarter").

    Returns
    -------
    pd.DataFrame
        Periodic returns in wide or long format.
    """

    df = df.copy()
    df.index = pd.to_datetime(df.index)

    # Resample to period-end prices
    periodic = (
        df[priceCol]
        .resample(freq)
        .last()
        .to_frame("Price")
    )

    # Compute returns
    if return_type == "log":
        periodic["Return"] = np.log(periodic["Price"]).diff()
    else:
        periodic["Return"] = periodic["Price"].pct_change()

    # Extract calendar components
    periodic["Year"] = periodic.index.year

    if freq.startswith("W"):
        periodic["Period"] = periodic.index.isocalendar().week.astype(int)
        default_label = "Week"
    elif freq.startswith("Q"):
        periodic["Period"] = periodic.index.quarter
        default_label = "Quarter"
    elif freq.startswith("Y") or freq.startswith("A"):
        periodic["Period"] = "Annual"
        default_label = "Year"
    else:  # Monthly
        periodic["Period"] = periodic.index.month
        default_label = "Month"

    period_label = period_label or default_label

    if output == "long":
        return (
            periodic
            .reset_index(drop=True)
            .rename(columns={"Period": period_label})[
                ["Year", period_label, "Return"]
            ]
        )

    # Wide format
    wide = (
        periodic
        .pivot(index="Year", columns="Period", values="Return")
        .sort_index()
    )

    # Friendly column labels
    if default_label == "Month":
        wide.columns = [
            pd.to_datetime(str(m), format="%m").strftime("%b")
            for m in wide.columns
        ]
    elif default_label == "Quarter":
        wide.columns = [f"Q{q}" for q in wide.columns]

    return wide


MetricRegistry.register(Investment_100())
MetricRegistry.register(TotalReturn())
MetricRegistry.register(CAGR())
MetricRegistry.register(AnnualizedReturn())
MetricRegistry.register(GeometricMean())
