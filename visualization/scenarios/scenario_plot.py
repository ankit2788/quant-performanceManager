import pandas as pd
from ..base import BasePlot


class ScenarioReturnsPlot(BasePlot):

    def __init__(
        self,
        data: pd.DataFrame,
        title: str = "Scenario Returns",
    ):
        """
        Parameters
        ----------
        data : DataFrame
            index = scenarios
            columns = Strategy, Benchmark, etc.
            values = returns (%)
        """
        super().__init__(title=title, yaxis_title="Returns (%)")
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


class ScenarioRiskPlot(BasePlot):

    def __init__(
        self,
        data: pd.DataFrame,
        metric_name: str = "Volatility",
    ):
        """
        data : DataFrame
            index = scenarios
            columns = Strategy, Benchmark
        """
        super().__init__(
            title=f"Scenario {metric_name}",
            yaxis_title=metric_name
        )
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



class ScenarioCompositePlot(BasePlot):

    def __init__(self, returns, vol, drawdown):
        super().__init__(title="Scenario Analysis")
        self.returns = returns
        self.vol = vol
        self.drawdown = drawdown

    def plot(self):
        fig = self._create_figure()

        # Example: plot returns only (extend later to subplots)
        for col in self.returns.columns:
            self._add_bar(fig, self.returns.index, self.returns[col], name=f"{col} Return")

        return self._finalize(fig)        