# core/engine.py

import pandas as pd
import numpy as np
from typing import List, Optional, Union, Any
from datetime import datetime

from .base import PerformanceContext, CrossAnalyticsContext
from .registry import MetricRegistry, CrossMetricRegistry
from .exceptions import BenchmarkRequiredError
from .datesfilter import get_date_range_summary, filter_dataframe, Period
from ..utils import validation, dates
# from ..utils import dates
from .. import metrics  # import all metrics modules so that metrics get registered with MetricRegistry
from .. import analytics


from ..transform import returns as transform_returns
from ..transform import normalization, resample, drawdown
from .config import performanceConfig, PerformanceConfig




FREQ_MAP = {
    "D": performanceConfig.calendar.trading_days,
    "W": performanceConfig.calendar.weeks_per_year,
    "M": performanceConfig.calendar.months_per_year,
    "Q": performanceConfig.calendar.quarters_per_year,
    "Y": 1,
}


class PerformanceEngine:

    def __init__(
        self,
        prices: pd.DataFrame,
        benchmarks: Optional[pd.DataFrame] = None,
        frequency: str = "D",
        rf_rate: float = 0.0,
        return_type: str = "log",
        config: PerformanceConfig = performanceConfig
    ):

        self.frequency = frequency
        self.rf_rate = rf_rate
        self.return_type = return_type
        self.config = config

        validation.validate_prices(prices)

        self.prices = prices.sort_index()
        self.benchmarks = benchmarks.sort_index() if benchmarks is not None else None

        self.context = PerformanceContext(
            frequency=frequency,
            ann_factor=FREQ_MAP.get(frequency, config.calendar.trading_days),
            rf_rate=rf_rate,
            return_type=return_type
        )

        self._cache = {}


    def _validate_prices(self, prices: pd.DataFrame):

        if not isinstance(prices.index, pd.DatetimeIndex):
            raise ValueError("Index must be DatetimeIndex.")

        if prices.isnull().all().all():
            raise ValueError("Price data is empty.")


    # ----------------------------------------------------------------------
    # Enhanced Date Filtering Methods
    # ----------------------------------------------------------------------
    
    def filter_data(self, 
                    start_date: Optional[Union[str, datetime, int]] = None,
                    end_date: Optional[Union[str, datetime, int]] = None,
                    period: Optional[Union[str, Period]] = None) -> 'PerformanceEngine':
        """
        Create a new engine instance with filtered data or filter in place
        
        Parameters:
        -----------
        start_date : str, datetime, int, optional
            Start date for filtering
        end_date : str, datetime, int, optional
            End date for filtering
        period : str or Period, optional
            Predefined period (e.g., '3Y', '5Y', 'YTD')
            
        Returns:
        --------
        PerformanceEngine : Filtered engine instance
        """
        # Filter prices
        filtered_prices = filter_dataframe(self.prices, start_date=start_date, end_date=end_date, period=period,raise_error=True)
        
        # Filter benchmarks if they exist
        filtered_benchmarks = None
        if self.benchmarks is not None:
            filtered_benchmarks = filter_dataframe(self.benchmarks, start_date=start_date, end_date=end_date, period=period, raise_error=True)
        
        # Return new engine
        return PerformanceEngine(
            prices=filtered_prices,
            benchmarks=filtered_benchmarks,
            frequency=self.frequency,
            rf_rate=self.rf_rate,
            return_type=self.return_type,
            config=self.config
        )

    # ----------------------------------------------------------------------
    # Filter data based on user request
    # ----------------------------------------------------------------------
    def getFilteredPeriod(self, start_date=None, end_date=None, period=None) -> pd.DataFrame:
        
        
        get_date_range_summary(df = self.prices, start_date=None, end_date=None, period=None)



    # ------------------------------------------------------------------ #
    # Returns Transformation
    # ------------------------------------------------------------------ #

    def _compute_returns(self, frequency: str = None):

        if frequency is None:
            frequency = self.context.frequency
        cache_name = f'returns_{frequency}'
        if cache_name in self._cache:
            return self._cache[cache_name]


        prices = self.prices.resample(frequency).last()
        returns = transform_returns.compute_returns(prices = prices,return_type=self.return_type)
        self._cache[cache_name] = returns
        return returns

   

    def _compute_benchmark_returns(self, frequency: str = None):


        if self.benchmarks is None:
            return None

        if frequency is None:
            frequency = self.context.frequency

        cache_name = f'benchmark_returns_{frequency}'

        prices = self.benchmarks.resample(frequency).last()
        b_ret = transform_returns.compute_returns(prices = prices,return_type=self.return_type)

        self._cache[cache_name] = b_ret
        return b_ret

    def get_returns(self, frequency: str = "D"):

        return self._compute_returns(frequency=self.context.frequency)




    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #

    def compute(self, metrics: List[str], **kwargs) -> pd.DataFrame:
        """
        Compute metrics for all strategies.
        kwargs may contain variables such as 
            - confidence: primarily used to compute risk metrics at the tail level
        """

        returns = self._compute_returns(frequency=self.context.frequency)
        benchmark_returns = self._compute_benchmark_returns(frequency=self.context.frequency)

        results = {}

        for col in returns.columns:
            strat_results = {}

            strat_ret = returns[col]

            if benchmark_returns is not None:
                benchmark = benchmark_returns.iloc[:, 0]  # single benchmark assumption
                aligned = pd.concat([strat_ret, benchmark], axis=1).dropna()
                strat_ret = aligned.iloc[:, 0]
                benchmark = aligned.iloc[:, 1]
            else:
                benchmark = None

            for metric_key in metrics:                
                # get metrics_name from the key provided. the mapping is available in config.yaml
                try:
                    metric = MetricRegistry.get(metric_key)
                except Exception as e:
                    print(f'{metric_key} not registered')
                    continue
                

                if metric.requires_benchmark and benchmark is None:
                    raise BenchmarkRequiredError(f"Metric '{metric}' requires benchmark.")

                strat_results[metric_key] = metric.compute(returns = strat_ret,\
                                                            benchmark = benchmark,\
                                                            context = self.context, \
                                                            **kwargs)

            results[col] = strat_results

        return pd.DataFrame(results)



    def compute_cross_metric(
        self,
        metrics: List[str],        
        **kwargs) -> Any:
        """
        Compute a cross‑portfolio metric (e.g., correlation matrix, rolling covariance).

        Parameters
        ----------
        metrics : List
            Name of the registered cross metric (e.g., 'correlation').
        **kwargs
            Additional arguments passed to the metric. For rolling metrics you may
            include 'window' and 'min_periods'. Other metric‑specific parameters
            (like method='spearman') are also passed through.

        Returns
        -------
        Any
            The result of the metric – could be a DataFrame (correlation matrix),
            a Series, or a dictionary of rolling results.
        """

        # Get the full returns DataFrame (all portfolios)
        returns = self._compute_returns(frequency=self.context.frequency)

        # Build context – extract window/min_periods from kwargs if present
        context = CrossAnalyticsContext(
            frequency=self.frequency,
            ann_factor=self.context.ann_factor,
            window=kwargs.pop('window', None),
            min_periods=kwargs.pop('min_periods', None)
        )

        output = {}
        for metric_key in metrics:
            try:
                metric = CrossMetricRegistry.get(metric_key)
            except Exception as e:
                print(f'{metric_key} not registered')
                continue

            output[metric_key] = metric.compute(returns, context, **kwargs)

        return output



    # ------------------------------------------------------------------ #
    # Rolling Metrics
    # ------------------------------------------------------------------ #

    def compute_rolling(
        self,
        metric_name: str,
        window: int,
        **kwargs
    ) -> pd.DataFrame:

        returns = self._compute_returns(frequency=self.context.frequency)
        metric = MetricRegistry.get(metric_name)

        rolling_results = {}

        for col in returns.columns:
            strat_ret = returns[col]

            rolling_metric = strat_ret.rolling(window).apply(
                lambda x: metric.compute(returns = pd.Series(x),benchmark = None,context = self.context, **kwargs),raw=False )

            rolling_results[col] = rolling_metric

        return pd.DataFrame(rolling_results)


    # ------------------------------------------------------------------ #
    # Normalized Prices
    # ------------------------------------------------------------------ #

    def get_normalized_prices(
        self,
        base: float = 100.0,
        start_date: Optional[pd.Timestamp] = None
    ) -> pd.DataFrame:
        """
        Rebase price series to a given base value (default 100).
        """

        cache_key = f"normalized_{base}_{start_date}"

        if cache_key in self._cache:
            return self._cache[cache_key]

        normalized = normalization.normalize_prices(self.prices,base=base,start_date=start_date)

        self._cache[cache_key] = normalized

        return normalized


    # ------------------------------------------------------------------ #
    # Gets Best/ worst days/ months
    # ------------------------------------------------------------------ #

    # def get_best_worst_days(
    #     self,
    #     base_port: str,
    #     n: int = 5,
    #     mode: str = "worst"  # "worst" or "best"
    # ) -> pd.DataFrame:
    #     """
    #     Compare all portfolios on the best/worst N days of base portfolio.
    #     base_port -> refers to the base strategy
    #     """

    #     returns = self._compute_returns()

    #     if base_port not in returns.columns:
    #         raise ValueError(f"{base_port} not found in returns")

    #     base_series = returns[base_port]

    #     if mode.lower() == "worst":
    #         selected_dates = base_series.nsmallest(n).index
    #     elif mode.lower() == "best":
    #         selected_dates = base_series.nlargest(n).index
    #     else:
    #         raise ValueError("mode must be 'worst' or 'best'")

    #     comparison = returns.loc[selected_dates]

    #     return comparison.sort_values(by=base_port)


    # def get_best_worst_months(
    #     self,
    #     base_port: str,
    #     n: int = 5,
    #     mode: str = "worst"
    # ) -> pd.DataFrame:
    #     """
    #     Compare all portfolios on best/worst N months of base portfolio.
    #     """

    #     returns = self._compute_returns()
    #     monthly = resample.to_monthly_returns(returns)

    #     if base_port not in monthly.columns:
    #         raise ValueError(f"{base_port} not found in returns")

    #     base_series = monthly[base_port]

    #     if mode == "worst":
    #         selected_dates = base_series.nsmallest(n).index
    #     elif mode == "best":
    #         selected_dates = base_series.nlargest(n).index
    #     else:
    #         raise ValueError("mode must be 'worst' or 'best'")

    #     comparison = monthly.loc[selected_dates]

    #     return comparison.sort_values(by=base_port)

    # # ------------------------------------------------------------
    # # ------- Drawdown Helper -------
    # # ------------------------------------------------------------

    # def _get_drawdown_period(self, underwater: pd.Series):
    #     valley = underwater.idxmin()

    #     peak_candidates = underwater.loc[:valley]
    #     peak = peak_candidates[peak_candidates == 0].index[-1]

    #     try:
    #         recovery = underwater.loc[valley:][underwater.loc[valley:] == 0].index[0]
    #     except IndexError:
    #         recovery = np.nan

    #     return peak, valley, recovery


    # def get_top_drawdowns(self, column: str, top: int = 5) -> pd.DataFrame:

    #     returns = self._compute_returns()[column]
    #     cumulative = drawdown.cumulative_returns(returns)
    #     underwater = drawdown.drawdown_series(returns)

    #     drawdowns = []
    #     uw = underwater.copy()

    #     for _ in range(top):

    #         if len(uw) == 0 or uw.min() == 0:
    #             break

    #         peak, valley, recovery = self._get_drawdown_period(uw)

    #         if pd.isna(recovery):
    #             period = uw.loc[:peak]
    #         else:
    #             period = uw.loc[peak:recovery]

    #         drawdowns.append((peak, valley, recovery))

    #         # remove period
    #         uw = uw.drop(period.index[1:-1])

    #     df = pd.DataFrame(drawdowns, columns=["Peak", "Valley", "Recovery"])

    #     if df.empty:
    #         return df

    #     df["Drawdown"] = [
    #         (cumulative.loc[p] - cumulative.loc[v]) / cumulative.loc[p]
    #         for p, v in zip(df["Peak"], df["Valley"])
    #     ]

    #     df["Duration"] = [
    #         (r - p).days if pd.notna(r) else np.nan
    #         for p, r in zip(df["Peak"], df["Recovery"])
    #     ]

    #     return df



