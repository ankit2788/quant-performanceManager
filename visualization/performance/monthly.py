import pandas as pd
import plotly.graph_objects as go
from typing import Union, Dict, List
from importlib import reload
from ...visualization import base
from ...core.config import sampleplotsConfig, PlotsConfig
reload(base)

class MonthlyHeatmapPlot(base.BasePlot):

    def __init__(
        self,
        data: pd.DataFrame,
        title: str = "Monthly Returns",
        config: PlotsConfig = sampleplotsConfig):
        """
        Parameters
        ----------
        data : DataFrame
            index = year
            columns = months (Jan, Feb, ...)
        """
        super().__init__(title=title, config=config)
        self.data = data

    def plot(self):
        self._validate_dataframe(self.data)

        fig = self._create_figure()

        text = None
        if self.plotsConfig.heatmap.showscale:
            text = self.data.round(2).astype(str)

        fig.add_trace(
            go.Heatmap(
                z=self.data.values,
                x=self.data.columns,
                y=self.data.index,
                colorscale=self.plotsConfig.heatmap.colorscale,
                text=text,
                texttemplate="%{text}",
                colorbar=dict(title="%"),
            )
        )

        width = self.plotsConfig.dimensions.heatmap.get("width", None)
        height = self.plotsConfig.dimensions.heatmap.get("height", None)

        if not width or not height:
            return self._finalize(fig)
        else: 
            return self._finalize(fig, dimensions=(width, height))




class MonthlyYearlyHeatmap(base.BasePlot):

    def __init__(
        self,
        data: pd.DataFrame,    # monthly and annual returns
        title: str = "Monthly Performance",
        config: PlotsConfig = sampleplotsConfig):
        """
        Parameters
        ----------
        data : DataFrame
            index = year
            columns = months (Jan, Feb, ...)
        """
        super().__init__(title=title, config=config, yaxis_title="Returns")
        self.data = data

    def plot(self):
        self._validate_dataframe(self.data)
        data_sorted = self.data.sort_index(ascending = False)

        fig = self._create_figure()

        # Display values as percentages with 1 decimal place
        values_percent = data_sorted * 100
        text = values_percent.round(1).astype(str) + "%"
        text = text.where(~data_sorted.isna(), "")  # Replace text where underlying data is NaN with empty string

        # Make sure year index is integer, then as string (no decimal)
        y_labels = data_sorted.index.astype(int).astype(str)

        fig.add_trace(
            go.Heatmap(
                z=values_percent.values,
                x=data_sorted.columns,
                y=y_labels,
                colorscale=self.plotsConfig.heatmap.colorscale,
                text=text.values,
                texttemplate="%{text}",
                colorbar=dict(title="%"),
            )
        )

        width = self.plotsConfig.dimensions.heatmap.get("width", None)
        height = self.plotsConfig.dimensions.heatmap.get("height", None)

        if not width or not height:
            return self._finalize(fig)
        else: 
            return self._finalize(fig, dimensions=(width, height))






# def plot_cross_sectional_monthly_heatmap(
#     monthly_returns_by_index: dict,
#     year: int,
#     title=None,
#     colorscale="RdYlGn",
#     row_height_px=35,
#     min_height_px=350,
#     max_height_px=1200,
#     exclude_indices: Union[str, Iterable[str], None] = None
# ):

#     """
#     Plot a cross-sectional heatmap of monthly returns for multiple indices
#     for a fixed calendar year.

#     Y-axis:
#         Index names (sorted by decreasing cumulative return)

#     X-axis:
#         Calendar months (Jan–Dec) + cumulative return for the year

#     Each cell represents the monthly return for an index in that month.
#     The final column shows the compounded (geometric) return over the year.

#     Parameters
#     ----------
#     monthly_returns_by_index : dict[str, pd.DataFrame]
#         Dictionary mapping index name to a DataFrame of monthly returns
#         in wide format (index=Year, columns=Month names).

#     year : int
#         Calendar year to visualize.

#     title : str, optional
#         Custom chart title. If None, a default title is generated.

#     colorscale : str or list
#         Plotly colorscale used for the heatmap.

#     row_height_px : int, default 35
#         Pixel height allocated per index row. Controls chart density.

#     min_height_px : int, default 350
#         Minimum total chart height in pixels.

#     max_height_px : int, default 1200
#         Maximum total chart height in pixels.

#     exclude_indices : str or iterable of str, optional
#         Index name(s) to exclude from the visualization.
#         Matching is case-insensitive.

#     Returns
#     -------
#     None
#         Displays an interactive Plotly heatmap.

#     Notes
#     -----
#     - Indices are automatically sorted by decreasing cumulative return.
#     - Chart height scales dynamically with the number of indices.
#     - Missing months are left blank.
#     - Color scale is symmetric around zero for visual comparability.
#     """


#     # Normalize exclude list
#     if exclude_indices is None:
#         exclude_set = set()
#     elif isinstance(exclude_indices, str):
#         exclude_set = {exclude_indices.lower()}
#     else:
#         exclude_set = {i.lower() for i in exclude_indices}

#     data = []

#     for index_name, df in monthly_returns_by_index.items():
#         # Exclude selected indices (case-insensitive)
#         if index_name.lower() in exclude_set:
#             continue

#         if year not in df.index:
#             continue

#         row = df.loc[year].copy()
#         row.name = index_name

#         # Cumulative return
#         row["Cumulative"] = (1 + row.dropna()).prod() - 1
#         data.append(row)

#     if not data:
#         raise ValueError(f"No data available for year {year} after exclusions")

#     heatmap_df = pd.DataFrame(data)

#     # Column order
#     month_order = ["Jan","Feb","Mar","Apr","May","Jun",
#                    "Jul","Aug","Sep","Oct","Nov","Dec","Cumulative"]
#     heatmap_df = heatmap_df.reindex(columns=month_order)

#     # Sort by decreasing cumulative return
#     heatmap_df = heatmap_df.sort_values("Cumulative", ascending=False)

#     # Symmetric color scale
#     abs_max = np.nanmax(np.abs(heatmap_df.values))
#     zmin, zmax = -abs_max, abs_max

#     # Dynamic height
#     n_indices = heatmap_df.shape[0]
#     height = int(
#         min(
#             max(n_indices * row_height_px, min_height_px),
#             max_height_px
#         )
#     )

#     fig = px.imshow(
#         heatmap_df,
#         labels=dict(x="Month", y="Index", color="Return"),
#         x=heatmap_df.columns,
#         y=heatmap_df.index,
#         color_continuous_scale=colorscale,
#         zmin=zmin,
#         zmax=zmax,
#         aspect="auto",
#         text_auto=".1%"
#     )

#     fig.update_layout(
#         title=title or f"Monthly & Cumulative Returns by Index – {year}",
#         height=height,
#         coloraxis_colorbar=dict(title="Return", tickformat=".0%"),
#         yaxis=dict(automargin=True)
#     )

#     fig.show()
#     return fig
