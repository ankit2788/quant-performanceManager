# metrics/distribution_metrics.py

import numpy as np
import pandas as pd

from ..core.base import BaseCrossMetric
from ..core.registry import CrossMetricRegistry



class Correlation(BaseCrossMetric):

    name = "correlation"

    def compute(self, returns, context, **kwargs):
        method = kwargs.get("method", "pearson")

        # Portfolio-level: combine all returns for each portfolio
        return returns.corr(method=method)        



CrossMetricRegistry.register(Correlation())