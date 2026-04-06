
import plotly.graph_objects as go
import pandas as pd
import re

from ..base import BasePlot
from ...core.config import sampleplotsConfig, PlotsConfig

class DrawdownPlot(BasePlot):

    def __init__(self, drawdown_periods: pd.DataFrame=None,
                config: PlotsConfig = sampleplotsConfig):
        """
        drawdown_periods: list of tuples [(start, end), ...]
        """
        super().__init__(title="Drawdowns", yaxis_title="Drawdown", config=config)
        
        # Check if drawdown_periods matches expected columns
        # Only columns with 'date' in their name are mandatory
        mandatory_columns = [col for col in [
            "Peak date",
            "Valley date",
            "Recovery date"
        ]]
        if drawdown_periods is not None:
            missing = [col for col in mandatory_columns if col not in drawdown_periods.columns]
            if missing:
                raise ValueError(
                    f"drawdown_periods must have date columns: {mandatory_columns}, "
                    f"but got: {drawdown_periods.columns.tolist()}"
                )
        self.drawdown_periods = drawdown_periods
        self.__resolveDDConfig()




    def __resolveDDConfig(self):
        __fillColor = self.plotsConfig.colors.drawdown.get("fillcolor","rgba(180,30,30,0.3)")
        __opacity = self.plotsConfig.colors.drawdown.get("opacity",1)

        _vals = list(map(float, re.findall(r"[\d.]+", __fillColor)))                            
        _alpha = _vals[3] if len(_vals) > 3 else 1.0
        r, g, b = [int(v) for v in _vals[:3]]
        _linecolor = f"rgba({r},{g},{b},{_alpha*1.5})"


        self._ddConfig = {"fillcolor": __fillColor, "opacity": __opacity, "lineColor": _linecolor}

    def plot(self, fig: go.Figure = None):
        if fig is None:
            fig = self._create_figure()


        # Add shaded drawdown regions
        if self.plotsConfig.drawdowns.show_drawdown:
            MAX_INDEX = max(len(self.drawdown_periods), self.plotsConfig.drawdowns.drawdown_periods)
            
            if self.drawdown_periods is not None:
                for index, row in self.drawdown_periods.iterrows():

                    start = row["Peak date"]
                    end = row["Valley date"]

                    # # fallback if no recovery
                    # if pd.isnull(end):
                    #     end = row["Valley date"]


                    fig.add_vrect(
                        x0=start,
                        x1=end,
                        fillcolor=self._ddConfig["fillcolor"],
                        opacity=self._ddConfig["opacity"] * (MAX_INDEX - index) / MAX_INDEX,
                        line_color=self._ddConfig["lineColor"],
                        line_width=1.5,   # keep visible regardless of fill fade
                        line_dash="solid",
                        # line_width=0.1,
                        layer="below"
                    )                        


        return self._finalize(fig)