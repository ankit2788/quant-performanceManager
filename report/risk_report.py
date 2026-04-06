# report/risk_report.py

import pandas as pd
from typing import Dict, Optional, List


from ..core.engine import PerformanceEngine
from ..core.config import performanceConfig
from ..report import formatting



class RiskReport:

    def __init__(self, engine: PerformanceEngine):
        self.engine = engine

    def build(self, \
        metrics: Optional[List[str]] = None,
        confidence: float = 0.95, \
        horizon = 1,
        simulations = 10000,
        random_state = 42):

        """
        confidence: required to generate metrics such as var/ cvar
        horizon: required to generate parameteric var
        simulations: to compute MC VaR, generate scenarios
        random_state: to compute MC VaR, generate scenarios
        """

        metrics = metrics or performanceConfig.metrics.default_risk_metrics
        kwargs = {"confidence": confidence, "horizon": horizon, "simulations": simulations, "random_state": random_state}
        results = self.engine.compute(metrics=metrics, **kwargs)

        return formatting.format_results_table(results, **kwargs)

