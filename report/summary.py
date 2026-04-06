# report/summary.py

import pandas as pd
from typing import List, Optional, Union
from importlib import reload

from ..core.engine import PerformanceEngine
from ..core.config import performanceConfig
from ..report import formatting

reload(formatting)

class PerformanceSummary:
    """
    Builds a summary performance table using registered metrics.
    """

    def __init__(self, engine: PerformanceEngine):
        self.engine = engine

    def build(
        self,
        metrics: Optional[List[str]] = None,
        sort_columns: bool = True,
        **kwargs
    ) -> pd.DataFrame:
        """
        Generate summary performance table.

        Parameters
        ----------
        metrics : list of metric names
            Must match MetricRegistry keys.
        sort_columns : bool
            Whether to sort strategy columns alphabetically.

        Returns
        -------
        pd.DataFrame
            Performance summary table.
        """
        metrics = metrics or performanceConfig.metrics.default_summary_metrics

        summary = self.engine.compute(metrics,**kwargs )

        if sort_columns:
            summary = summary.sort_index(axis=1)

        return formatting.format_results_table(summary, **kwargs) 



class PeriodicPerformanceSummary(): 
    def __init__(self, 
                engine: PerformanceEngine,
                period: str = "A",  # "A"=annual, "M"=monthly, "Q"=quarterly, or any pandas offset alias
                ):
        self.engine = engine
        self.period = period
        self.__format = "%d %b %Y" 
        if period[0].upper() == "M" :
            self.__format = "%b %Y" 
        elif period[0].upper() == "A" :
            self.__format = "%Y" 
            

    def build(
        self,
        metrics: Optional[List[str]] = None,
        sort_columns: bool = True,
        **kwargs
    ) -> pd.DataFrame:
        """
        Generate a table of performance metrics computed per period (annual, monthly, custom).

        Parameters
        ----------
        period : str
            Pandas offset alias for resampling ('A' - annual, 'M' - monthly, etc.).
        metrics : list of metric names
            Performance metrics to compute.
        sort_columns : bool
            Whether to sort columns alphabetically.

        Returns
        -------
        pd.DataFrame
            Performance metrics for each period.
        """

        metrics = metrics or performanceConfig.metrics.default_periodic_summary_metrics
        prices = self.engine.prices
        # returns = self.engine.get_returns(frequency=self.engine.context.frequency)
        returns = self.engine.get_returns()

        # Resample returns by period end
        if isinstance(self.period, list):
            # in case the period is custom dates
            custom_dates = pd.to_datetime(self.period)
            # create target index
            custom_df = pd.DataFrame(index=custom_dates)            

            # When using .resample, a Resampler object (an iterable of (period, df) tuples) is returned, 
            # but pd.merge_asof returns a DataFrame. 
            # To match .resample's expected output (an iterable), we manually construct this:
            grouped_price = [
                (date, pd.DataFrame(prices.loc[:date].tail(1)).copy())
                for date in custom_df.index
                if not pd.DataFrame(prices.loc[:date].tail(1)).empty
            ]

        else:
            grouped_price = prices.resample(self.period)
            grouped_return = returns.resample(self.period)

        # Compute metrics per period; collect period metrics in a list, then concat
        period_result_dict = {}
        for metric in metrics:
            period_result_dict[metric] = []
        for period_end, period_price in grouped_price:

            # Create a new PerformanceEngine instance for the period, using period_returns as prices.
            period_engine = PerformanceEngine(prices=period_price, config=performanceConfig)
            # For every metric, create a separate periodic performance across all columns in period_price

            for metric in metrics:                
                
                metric_result = period_engine.compute([metric], **kwargs)
                metric_result["Period"] = f'{period_end.strftime(self.__format)}'
                metric_result = metric_result.set_index("Period", drop = True)

                # metric_dict[metric] = metric_result
                # Each metric gets a row with all columns and period
                
                period_result_dict[metric].append(metric_result)


        # Combine results and set Period as first column / index
        results = {}
        for metric in metrics:
            new_metric = formatting.format_metric_name(metric)
            results[new_metric] = pd.concat(period_result_dict[metric])

            if sort_columns:
                results[new_metric] = results[new_metric].sort_index(axis=1)

            results[new_metric] = formatting.format_period_results_table(results[new_metric], **kwargs)

        return results
