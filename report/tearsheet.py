# report/tear_sheet.py

from typing import Dict, Union
import pandas as pd

from ..core.engine import PerformanceEngine
from ..core.config import performanceConfig


from .summary import PerformanceSummary
from .risk_report import RiskReport
from .cross_portfolio import CrossReport
from .rolling import RollingReport




class TearSheet:
    """
    High-level performance report aggregator.

    Aggregates:
        - Summary metrics
        - Risk metrics
        - Normalized prices
        - Rolling analytics
        - Drawdown diagnostics
    """

    def __init__(self, engine: PerformanceEngine):
        self.engine = engine

        self.summary = PerformanceSummary(engine)
        self.risk = RiskReport(engine)
        self.rolling = RollingReport(engine)
        self.cross_analytics = CrossReport(engine)

    def build(
        self,
        confidence: float = 0.95, \
        horizon: int = 1,
        simulations: int = 10000,
        random_state: Union[int, None] = 42,
        rolling_window: int = performanceConfig.calendar.trading_days,
        top_drawdowns: int = 5,
        method_correlation = "pearson",
        base_portfolio: Union[str, None] = None
    ) -> Dict[str, pd.DataFrame]:

        report: Dict[str, pd.DataFrame] = {}

        kwargs = {"confidence": confidence, "horizon": horizon, "simulations": simulations, "random_state": random_state}


        # ---------------------------------------------------
        # 1. Performance Summary
        # ---------------------------------------------------

        report["summary"] = self.summary.build(**kwargs)

        # ---------------------------------------------------
        # 2. Risk Report (VaR, CVaR, Tail metrics etc.)
        # ---------------------------------------------------
        report["risk"] = self.risk.build(**kwargs)

        # ---------------------------------------------------
        # 3. Normalized Price Index
        # ---------------------------------------------------
        report["normalized_prices"] = self.engine.get_normalized_prices()

        # ---------------------------------------------------
        # 4. Generate cross portfolio analytics
        # ---------------------------------------------------
        kwargs = {"method": method_correlation}
        report["cross_portfolio"] = self.cross_analytics.build(**kwargs)


        # ---------------------------------------------------
        # 4. Rolling Metrics
        # ---------------------------------------------------
        # report["rolling_cagr"] = self.rolling.cagr(window=rolling_window)
        # report["rolling_sharpe"] = self.rolling.sharpe(window=rolling_window)
        # report["rolling_volatility"] = self.rolling.volatility(window=rolling_window)
        # report["rolling_beta"] = self.rolling.beta(window=rolling_window)
        # report["rolling_calmar"] = self.rolling.calmar(window=rolling_window)

        # ---------------------------------------------------
        # 5. Drawdowns
        # ---------------------------------------------------
        # report["drawdown_series"] = self.rolling.drawdown()

        # # Optional: include top drawdown table per strategy
        # drawdown_tables = {}
        # for col in self.engine._compute_returns().columns:
        #     drawdown_tables[col] = self.engine.get_top_drawdowns(
        #         column=col,
        #         top=top_drawdowns
        #     )

        # report["top_drawdowns"] = drawdown_tables

        return report
