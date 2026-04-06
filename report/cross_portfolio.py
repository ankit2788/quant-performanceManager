# report/cross_report.py

import pandas as pd
from typing import Dict, Optional, List, Any, Union

from ..core.engine import PerformanceEngine
from ..core.config import performanceConfig


class CrossReport:
    """
    Generate cross‑portfolio analytics reports.
    """

    def __init__(self, engine: PerformanceEngine):
        """
        Parameters
        ----------
        engine : PerformanceEngine
            The engine instance containing the portfolio returns.
        """
        self.engine = engine

    def build(
        self,
        metrics: Optional[List[str]] = None,
        include_rolling: bool = False,
        rolling_window: int = 60,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Build a cross‑portfolio analytics report.

        Parameters
        ----------
        metrics : list of str, optional
            List of cross metrics to compute. If None, a default set is used.
        include_rolling : bool, default True
            Whether to include rolling correlations.
        rolling_window : int, default 60
            Window size for rolling correlations.
        **kwargs
            Additional arguments passed to the individual metric computations.

        Returns
        -------
        Dict[str, Any]
            A dictionary containing the report components:
            - 'correlation_matrix' : pd.DataFrame
            - 'covariance_matrix' : pd.DataFrame
            - 'rolling_stats' : pd.DataFrame (summary stats of rolling correlations)
            - ... any additional metrics.
        """

        metrics = metrics or performanceConfig.cross_analytics.default_analytics

        return self.engine.compute_cross_metric(metrics, **kwargs)

