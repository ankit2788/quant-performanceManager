# metrics/relative_metrics.py

import numpy as np
import pandas as pd

from ..core.base import BaseMetric
from ..core.registry import MetricRegistry



class Beta(BaseMetric):
    name = "beta"
    requires_benchmark = True

    def compute(self, returns, benchmark, context, **kwargs):
        cov = returns.cov(benchmark)
        var = benchmark.var()

        if var == 0:
            return np.nan

        return cov / var


class Alpha(BaseMetric):
    name = "alpha"
    requires_benchmark = True

    def compute(self, returns, benchmark, context, **kwargs):

        beta = returns.cov(benchmark) / benchmark.var()

        excess_strategy = returns.mean() * context.ann_factor - context.rf_rate
        excess_benchmark = benchmark.mean() * context.ann_factor - context.rf_rate

        return excess_strategy - beta * excess_benchmark


class TrackingError(BaseMetric):
    name = "tracking_error"
    requires_benchmark = True

    def compute(self, returns, benchmark, context, **kwargs):
        diff = returns - benchmark
        return diff.std(ddof=1) * np.sqrt(context.ann_factor)


class InformationRatio(BaseMetric):
    name = "information_ratio"
    requires_benchmark = True

    def compute(self, returns, benchmark, context, **kwargs):

        diff = returns - benchmark
        te = diff.std(ddof=1)

        if te == 0:
            return np.nan

        return np.sqrt(context.ann_factor) * diff.mean() / te


MetricRegistry.register(Beta())
MetricRegistry.register(Alpha())
MetricRegistry.register(TrackingError())
MetricRegistry.register(InformationRatio())
