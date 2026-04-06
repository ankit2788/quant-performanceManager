"""
Base plotting abstractions for visualization layer.

All plot classes should inherit from BasePlot and implement the `plot()` method.
"""

from typing import Optional, Dict, Any, Tuple
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
from importlib import reload

from ..core.config import sampleplotsConfig, PlotsConfig
from ..visualization import config as visConfig




class BasePlot:
    """
    Base class for all visualization plots.

    Responsibilities:
    -----------------
    - Provide a consistent interface (`plot`)
    - Apply common layout / styling
    - Handle figure creation lifecycle

    Subclasses MUST implement:
    --------------------------
    - plot() -> go.Figure
    """

    def __init__(
        self,
        title: Optional[str] = None,
        xaxis_title: Optional[str] = None,
        yaxis_title: Optional[str] = None,
        config: PlotsConfig = sampleplotsConfig
    ):
        self.title = title
        self.xaxis_title = xaxis_title
        self.yaxis_title = yaxis_title

        self.plotsConfig = config

        visConfig.setup_visualization(plotConfig=self.plotsConfig)
        



    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def plot(self) -> go.Figure:
        """
        Main method to generate the plot.

        Must be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement `plot()` method")

    # ------------------------------------------------------------------
    # Helper Methods (Reusable across plots)
    # ------------------------------------------------------------------

    def _create_figure(self) -> go.Figure:
        """
        Initialize a blank Plotly figure.
        """
        return go.Figure()

    def _apply_layout(self, fig: go.Figure, dimensions: Tuple[int, int] = None) -> go.Figure:
        """
        Apply standard layout across all plots.
        """


        width = self.plotsConfig.dimensions.default_dim["width"] if dimensions is None else dimensions[0]
        height = self.plotsConfig.dimensions.default_dim["height"] if dimensions is None else dimensions[1]  


        # Prepare yaxis, multiply labels by 100 if "%" in title
        yaxis_config = dict(
            title = self.yaxis_title,
            showgrid = self.plotsConfig.showgrid.yaxis
        )

        if self.yaxis_title and "%" in self.yaxis_title:
            yaxis_config["tickformat"] = ".2f"
            yaxis_config["ticksuffix"] = "%"

        fig.update_layout(
            title=self.title,
            width=width,
            height=height,
            template=self.plotsConfig.setup.template,
            showlegend=self.plotsConfig.legend.showLegend,
            legend=dict(
                orientation=self.plotsConfig.legend.orientation,
                x=self.plotsConfig.legend.x,
                y=self.plotsConfig.legend.y
            ),
            xaxis=dict(
                title=self.xaxis_title,
                showgrid=self.plotsConfig.showgrid.xaxis
            ),
            yaxis=yaxis_config
            # margin=dict(l=40, r=40, t=60, b=40),
        )
        return fig

    def _finalize(self, fig: go.Figure, dimensions: Tuple[int, int] = None) -> go.Figure:
        """
        Final step before returning the figure.
        """
        return self._apply_layout(fig, dimensions)

    # ------------------------------------------------------------------
    # Common Plot Helpers
    # ------------------------------------------------------------------

    def _add_line(
        self,
        fig: go.Figure,
        x,
        y,
        name: str,
        mode: str = "lines",
        line: Optional[Dict[str, Any]] = None,
    ):
        """
        Add a line trace to the figure.
        """
        fig.add_trace(
            go.Scatter(
                x=x,
                y=y,
                mode=mode,
                name=name,
                line=line or {},
            )
        )

    def _add_bar(
        self,
        fig: go.Figure,
        x,
        y,
        name: str,
        marker: Optional[Dict[str, Any]] = None,
    ):
        """
        Add a bar trace to the figure.
        """
        fig.add_trace(
            go.Bar(
                x=x,
                y=y,
                name=name,
                marker=marker or {},
            )
        )

    def _add_heatmap(
        self,
        fig: go.Figure,
        z,
        x=None,
        y=None,
    ):
        """
        Add a heatmap trace.
        """
        fig.add_trace(
            go.Heatmap(
                z=z,
                x=x,
                y=y,
                colorscale=self.plotsConfig.heatmap.colorscale,
                showscale=self.plotsConfig.heatmap.showscale,
            )
        )

    def _add_vline(
        self,
        fig: go.Figure,
        x,
    ):
        """
        Add vertical line (e.g., events, drawdowns).
        """
        fig.add_vline(
            x=x,
            line=dict(color=self.plotsConfig.lines.vline["color"], dash=self.plotsConfig.lines.vline["dash"]),
        )

    def _add_hline(
        self,
        fig: go.Figure,
        y    ):
        """
        Add horizontal line (e.g., thresholds).
        """
        fig.add_hline(
            y=y,
            line=dict(color=self.plotsConfig.lines.hline["color"], dash=self.plotsConfig.lines.hline["dash"]),
        )

    # ------------------------------------------------------------------
    # Validation Helpers (Optional but useful)
    # ------------------------------------------------------------------

    def _validate_series(self, series, name: str = "Series"):
        """
        Basic validation for pandas Series-like input.
        """
        if series is None:
            raise ValueError(f"{name} cannot be None")

        if not hasattr(series, "index"):
            raise TypeError(f"{name} must have an index")

        if len(series) == 0:
            raise ValueError(f"{name} cannot be empty")

    def _validate_dataframe(self, df, name: str = "DataFrame"):
        """
        Basic validation for pandas DataFrame-like input.
        """
        if df is None:
            raise ValueError(f"{name} cannot be None")

        if not hasattr(df, "columns"):
            raise TypeError(f"{name} must have columns")

        if len(df) == 0:
            raise ValueError(f"{name} cannot be empty")