# report/rolling.py

import pandas as pd

from ..core.engine import PerformanceEngine
from ..core.config import performanceConfig



class RollingReport:

    def __init__(self, engine: PerformanceEngine):
        self.engine = engine

    # List of available rolling metrics in RollingReport
    AVAILABLE_ROLLING_METRICS = [
        "annual_return",
        "cagr",
        "sharpe",
        "volatility",
        "beta",
        "calmar",
        "max_drawdown"
    ]


    # ---------------------------------------------------
    # Rolling Return Metrics
    # ---------------------------------------------------

    def annual_return(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        """
        Rolling annualized arithmetic return.
        """
        return self.engine.compute_rolling(performanceConfig.metrics.keys["ann_return"], window)

    def cagr(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        """
        Rolling CAGR over the window.
        """
        return self.engine.compute_rolling(performanceConfig.metrics.keys["cagr"], window)


    # ---------------------------------------------------
    # Core Risk Metrics
    # ---------------------------------------------------

    def sharpe(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        metric_name = "sharpe"
        return self.engine.compute_rolling(metric_name, window)

    def volatility(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        metric_name = "vol"
        return self.engine.compute_rolling(metric_name, window)

    def beta(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        metric_name = "beta"
        return self.engine.compute_rolling(metric_name, window)

    def calmar(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        metric_name = "calmar"
        return self.engine.compute_rolling(metric_name, window)

    def max_drawdown(self, window: int = performanceConfig.calendar.trading_days) -> pd.DataFrame:
        metric_name = "max_drawdown"
        return self.engine.compute_rolling(metric_name, window)

    # ---------------------------------------------------
    # Drawdown Series (not rolling metric)
    # ---------------------------------------------------

    def drawdown(self) -> pd.DataFrame:
        return self.engine.get_drawdowns()