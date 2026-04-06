import pandas as pd
import cufflinks
from plotly.offline import init_notebook_mode
from importlib import reload
import plotly.graph_objects as go

from ...visualization import base
from ..timeseries import drawdown
from ...core.config import sampleplotsConfig, PlotsConfig
# from ..base import BasePlot

reload(base)
reload(drawdown)
init_notebook_mode(connected=True)
cufflinks.go_offline()






class CumulativePerformancePlot(base.BasePlot):

    def __init__(self, data: pd.DataFrame, 
                    title="Cumulative Performance",
                    config: PlotsConfig = sampleplotsConfig):
        """
        Parameters
        ----------
        """
        super().__init__(title=title, yaxis_title="Value", config=config)
        
        # convert data into a pandas dataframe
        self.data = data
        

    def plot(self, drawdownInfo: pd.DataFrame = None):
        fig = self._create_figure()

        data = self.data.normalize()
        for name, series in data.items():
            self._validate_series(series, name)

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

        