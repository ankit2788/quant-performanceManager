import pandas as pd
from ..base import BasePlot


class AssetAllocationPlot(BasePlot):

    def __init__(
        self,
        data: pd.DataFrame,
        normalize: bool = True,
        title: str = "Asset Allocation",
    ):
        """
        Parameters
        ----------
        data : DataFrame
            index = datetime
            columns = assets (including Cash optionally)
            values = either weights OR absolute values

        normalize : bool
            If True → converts to weights (sums to 1)
        """
        super().__init__(title=title, yaxis_title="Weight")
        self.data = data
        self.normalize = normalize

    def plot(self):
        self._validate_dataframe(self.data)

        df = self.data.copy()

        # Normalize if needed
        if self.normalize:
            df = df.div(df.sum(axis=1), axis=0)

        fig = self._create_figure()

        # Stackplot via area chart
        for col in df.columns:
            fig.add_trace(
                dict(
                    type="scatter",
                    x=df.index,
                    y=df[col],
                    mode="lines",
                    stackgroup="one",
                    name=col,
                )
            )

        return self._finalize(fig)