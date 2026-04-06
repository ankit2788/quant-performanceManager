# metrics/risk_metrics.py

import numpy as np
import pandas as pd

from ..core.base import BaseMetric
from ..core.registry import MetricRegistry



class AnnualizedVol(BaseMetric):
    name = "vol"

    def compute(self, returns, benchmark, context, **kwargs):
        return returns.std(ddof=1) * np.sqrt(context.ann_factor)


class DownsideDeviation(BaseMetric):
    name = "downside_vol"

    def compute(self, returns, benchmark, context, **kwargs):
        downside = returns[returns < 0]
        return downside.std(ddof=1) * np.sqrt(context.ann_factor)


class SharpeRatio(BaseMetric):
    name = "sharpe"

    def compute(self, returns, benchmark, context, **kwargs):
        excess = returns - context.rf_rate / context.ann_factor
        vol = excess.std(ddof=1)

        if vol == 0:
            return np.nan

        return np.sqrt(context.ann_factor) * excess.mean() / vol


class SortinoRatio(BaseMetric):
    name ="sortino"

    def compute(self, returns, benchmark, context, **kwargs):
        excess = returns - context.rf_rate / context.ann_factor
        downside = excess[excess < 0]

        if len(downside) == 0:
            return np.nan

        downside_vol = downside.std(ddof=1)

        if downside_vol == 0:
            return np.nan

        return np.sqrt(context.ann_factor) * excess.mean() / downside_vol


MetricRegistry.register(AnnualizedVol())
MetricRegistry.register(DownsideDeviation())
MetricRegistry.register(SharpeRatio())
MetricRegistry.register(SortinoRatio())
