import pandas as pd
from ..base import BasePlot
from ...core.config import sampleplotsConfig, PlotsConfig


class AnnualPerformancePlot(BasePlot):

    def __init__(self, data: pd.DataFrame, 
                    title="Annual Returns", 
                    config: PlotsConfig = sampleplotsConfig):

        super().__init__(title=title, yaxis_title="Returns (%)", config=config)
        self.data = data

    def plot(self):
        self._validate_dataframe(self.data)

        fig = self._create_figure()

        for col in self.data.columns:
            self._add_bar(
                fig,
                x=self.data.index,
                y=self.data[col],
                name=col
            )

        return self._finalize(fig)