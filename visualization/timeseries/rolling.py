import pandas as pd
import cufflinks
from plotly.offline import init_notebook_mode
from importlib import reload
import plotly.graph_objects as go

from ...visualization import base
from ..timeseries import drawdown
from ...core.config import sampleplotsConfig, PlotsConfig


reload(base)
reload(drawdown)
init_notebook_mode(connected=True)
cufflinks.go_offline()


class RollingMetricPlot(base.BasePlot):

    def __init__(self, data: pd.DataFrame, metric_name="Metric (%)",
                    config: PlotsConfig = sampleplotsConfig):
        """
        data: pd.DataFrame
            A pandas DataFrame where each column represents a rolling metric series, e.g.,
                "Strategy_6M", "Strategy_12M", "Benchmark_6M". 
            Each column should contain pd.Series with DateTime index.
        """
        

        super().__init__(title=f"Rolling {metric_name}", yaxis_title=metric_name, config=config)
        self.data = data

    def plot(self, drawdownInfo: pd.DataFrame = None):
        fig = self._create_figure()

        for name, series in self.data.items():
            self._add_line(
                fig,
                x=series.index,
                y=series.values,
                name=name
            )

        # add drawdown info
        fig = drawdown.DrawdownPlot(drawdown_periods=drawdownInfo, config=self.plotsConfig).plot(fig = fig)
        width = self.plotsConfig.dimensions.timeseries.get("width", None)
        height = self.plotsConfig.dimensions.timeseries.get("height", None)

        if not width or not height:
            return self._finalize(fig)
        else: 
            return self._finalize(fig, dimensions=(width, height))


        return self._finalize(fig)