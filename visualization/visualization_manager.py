from .timeseries import cumulative, drawdown, rolling
from .performance import monthly, annual
from .allocation import asset_allocation
from .scenarios import scenario_plot
from ..visualization import utils

from ..core.config import sampleplotsConfig, PlotsConfig
from ..visualization import config as visConfig
from ..core import engine

from ..report import rolling as rollingReport
from ..report import summary as portSummary
from ..metrics import drawdown_metrics

from importlib import reload
from typing import Tuple

import pandas as pd
import datetime

reload(rollingReport)


class VisualizationEngine:

    def __init__(
        self,
        priceData: pd.DataFrame,
        strategyCol: str = None,
        plotConfig: PlotsConfig = sampleplotsConfig,        
        performanceEngine: engine.PerformanceEngine = None 

    ):

        self.plotsConfig = plotConfig
        self.priceData = priceData
        self.perfEngine = performanceEngine
        self.__strategyCol = strategyCol if strategyCol is not None else priceData.columns[0]

        visConfig.setup_visualization(plotConfig=plotConfig)

        self._cache = {}


        # compute some stats as needed
        self._returns = self.perfEngine._compute_returns(frequency=self.perfEngine.context.frequency)
        self._drawdown = drawdown_metrics.Drawdown().gen_drawdown_table(returns = self._returns[self.__strategyCol], top=5)


    # ---------------------------------------------------
    # TIMESERIES
    # ---------------------------------------------------

    def cumulative_performance(self):


        # compute cumulative performance            
        fig = cumulative.CumulativePerformancePlot(data = self.priceData, 
                                                    title = "Cumulative Performance", 
                                                    config=self.plotsConfig).plot(drawdownInfo=self._drawdown)
        
        return fig


    def rollingPlot(self, metricName: str,
                    windows: Tuple =(126, 252),
                    rollingData: pd.DataFrame = None):

        if self.perfEngine is None and rollingData is None:
            raise ValueError("Either 'perfEngine' or 'rollingData' must be provided.")

        # Check if the requested metricName is available in RollingReport
        available_metrics = getattr(rollingReport.RollingReport, "AVAILABLE_ROLLING_METRICS", [])
        if metricName not in available_metrics:
            raise ValueError(f"Metric '{metricName}' is not available for rolling computation. Available metrics: {available_metrics}")

        

        rollData = {}
        
        if self.perfEngine:
            roll_func = getattr(rollingReport.RollingReport(engine=self.perfEngine), metricName)

            # compute rolling Data
            for _win in windows:                
                rollData[f'roll_{_win}'] = roll_func(window=_win)

        else:
            if rollingData:
                rollData["metricName"] = rollingData

        # Combine all items in rollData (a dict of label: pd.Series/DataFrame) into a single DataFrame for plotting
        data = pd.DataFrame()
        for k, v in rollData.items():
            if isinstance(v, pd.Series):
                data[k] = v
            elif isinstance(v, pd.DataFrame):
                # Add v's columns with a prefix
                for col in v.columns:
                    data[f"{k}_{col}"] = v[col]

        fig = rolling.RollingMetricPlot(data, metric_name="Volatility", config=self.plotsConfig).plot(drawdownInfo=self._drawdown)

        return fig        

    # # ---------------------------------------------------
    # # PERFORMANCE
    # # ---------------------------------------------------

    # def monthly_performance(self, 
    #                         monthlyReturns: pd.DataFrame = None):

    #     if self.perfEngine is None:
    #         raise ValueError("'perfEngine'  must be provided.")

    #     monthlySummaryData = portSummary.PeriodicPerformanceSummary(engine=self.perfEngine, 
    #                                                                 period = "M").build(metrics=["total_return"])

    #     fig = monthly.MonthlyHeatmapPlot(monthlySummaryData, title="Monthly Returns (%)",
    #                                     config=self.plotsConfig).plot()
    #     return fig

    # def annual_performance(self):

    #     df = compute_annual_performance(self.portfolio[self.return_col])
    #     fig = AnnualPerformancePlot(df).plot()
    #     return fig

    # # ---------------------------------------------------
    # # ALLOCATION
    # # ---------------------------------------------------

    # def asset_allocation(self, asset_cols):

    #     df = self.portfolio[asset_cols]
    #     fig = AssetAllocationPlot(df).plot()
    #     return fig

    # # ---------------------------------------------------
    # # SCENARIO
    # # ---------------------------------------------------

    # def scenario_analysis(self, returns_df, vol_df=None, dd_df=None):

    #     figs = {}

    #     figs["returns"] = ScenarioReturnsPlot(returns_df).plot()

    #     if vol_df is not None:
    #         figs["volatility"] = ScenarioRiskPlot(vol_df, "Volatility").plot()

    #     if dd_df is not None:
    #         figs["drawdown"] = ScenarioRiskPlot(dd_df, "Max Drawdown").plot()

    #     return figs

    # # ---------------------------------------------------
    # # TEARSHEET 
    # # ---------------------------------------------------

    # def tearsheet(self):

    #     figs = {}

    #     figs["cumulative"] = self.cumulative_performance()
    #     figs["drawdown"] = self.drawdowns()
    #     figs["volatility"] = self.rolling_volatility()
    #     figs["monthly"] = self.monthly_performance()
    #     figs["annual"] = self.annual_performance()

    #     return figs