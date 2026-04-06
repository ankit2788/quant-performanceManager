# metrics/distribution_metrics.py

import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis


from ..core.base import BaseMetric
from ..core.registry import MetricRegistry




class Skewness(BaseMetric):
    name = "skew"

    def compute(self, returns, benchmark, context, **kwargs):
        return skew(returns)


class KurtosisMetric(BaseMetric):
    name = "kurtosis"

    def compute(self, returns, benchmark, context, **kwargs):
        return kurtosis(returns, fisher=True)


MetricRegistry.register(Skewness())
MetricRegistry.register(KurtosisMetric())
