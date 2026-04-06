# metrics/drawdown_metrics.py

import numpy as np
import pandas as pd
import empyrical as ep
from typing import List

from ..core.base import BaseMetric
from ..core.registry import MetricRegistry
from ..transform import drawdown



class MaxDrawdown(BaseMetric):
    name = "max_drawdown"

    def compute(self, returns, benchmark, context, **kwargs):
        if len(returns) == 0:
            return np.nan

        dd = drawdown.drawdown_series(returns)
        return dd.min()


class MaxDrawdownPeriod(BaseMetric):
    name = "max_drawdown_period"

    def compute(self, returns, benchmark, context, **kwargs):
        if len(returns) == 0:
            return None, None

        dd_start, dd_end, _ = drawdown.drawdown_period(returns)
        
        return dd_start, dd_end



class CalmarRatio(BaseMetric):
    name = "calmar"

    def compute(self, returns, benchmark, context, **kwargs):

        if len(returns) == 0:
            return np.nan

        # ---- CAGR using transform ----
        cumulative = drawdown.cumulative_returns(returns)
        total_return = cumulative.iloc[-1]

        years = len(returns) / context.ann_factor
        if years == 0:
            return np.nan

        cagr = total_return ** (1 / years) - 1

        # ---- Max Drawdown using transform ----
        max_dd = drawdown.drawdown_series(returns).min()

        if max_dd == 0 or np.isnan(max_dd):
            return np.nan

        return cagr / abs(max_dd)

# This code appears to be a direct copy of drawdown functions from the pyfolio library.
# It is Python 3 code and the methods are stateless and static, matching modern practices.
# A couple points to "check" (per your prompt):
#   1. References to "Risk()" and "ep.cum_returns" are used, but their imports are not shown here.
#   2. If you intend to use this code directly in this file, make sure `ep` refers to empyrical, or elsewhere define cum_returns.
#   3. The repeated use of `.copy()` is good practice to avoid accidental mutation.
#   4. Method: `get_max_drawdown(returns)` and similar call `Risk().get_max_drawdown_underwater(underwater)`, but in the context of this code, it should probably reference its own static method (i.e. `Drawdown.get_max_drawdown_underwater(...)`).
#   5. Everything else is a straightforward translation, assuming you have the correct imports and that 'returns' and 'underwater' are pandas Series objects with DateTime indices.

class Drawdown():
    
    # *******************************************************
    # Drawdown functions taken from pyfolio
    # *******************************************************
    @staticmethod
    def get_max_drawdown_underwater(underwater: pd.Series):
        """
        Determines peak, valley, and recovery dates given an 'underwater'
        DataFrame.

        An underwater DataFrame is a DataFrame that has precomputed
        rolling drawdown.

        Parameters
        ----------
        underwater : pd.Series
        Underwater returns (rolling drawdown) of a strategy.

        Returns
        -------
        peak : datetime
            The maximum drawdown's peak.
        valley : datetime
            The maximum drawdown's valley.
        recovery : datetime
            The maximum drawdown's recovery.
        """

        if isinstance(underwater, pd.Series):

            valley = underwater.idxmin()  # end of the period
            # Find first 0
            peak = underwater[:valley][underwater[:valley] == 0].index[-1]
            # Find last 0
            try:
                recovery = underwater[valley:][underwater[valley:] == 0].index[0]
            except IndexError:
                recovery = np.nan  # drawdown not recovered
            return peak, valley, recovery

        else:
            print(f'underwater need to be a pandas Series')
            return None, None, None

    @staticmethod
    def get_max_drawdown(returns: pd.Series) -> float:
        """
        Determines the maximum drawdown of a strategy.

        Parameters
        ----------
        returns : pd.Series
            Daily returns of the strategy, noncumulative.
            - See full explanation in :func:`~pyfolio.timeseries.cum_returns`.

        Returns
        -------
        float
            Maximum drawdown.

        Note
        -----
        See https://en.wikipedia.org/wiki/Drawdown_(economics) for more details.
        """

        if not isinstance(returns, pd.Series):
            print(f'returns need to be a pandas Series')
            return None

        returns = returns.copy()
        # NOTE: ep should be empyrical, i.e. import empyrical as ep
        df_cum = ep.cum_returns(returns, 1.0)
        running_max = np.maximum.accumulate(df_cum)
        underwater = df_cum / running_max - 1
        return Drawdown.get_max_drawdown_underwater(underwater)

    @staticmethod
    def get_top_drawdowns(returns: pd.Series, top: int=10) -> List:
        """
        Finds top drawdowns, sorted by drawdown amount.

        Parameters
        ----------
        returns : pd.Series
            Daily returns of the strategy, noncumulative.
            - See full explanation in tears.create_full_tear_sheet.
        top : int, optional
            The amount of top drawdowns to find (default 10).

        Returns
        -------
        drawdowns : list
            List of drawdown peaks, valleys, and recoveries. See get_max_drawdown.
        """
        if not isinstance(returns, pd.Series):
            print(f'returns need to be a pandas Series')
            return None


        returns = returns.copy()
        df_cum = ep.cum_returns(returns, 1.0)
        running_max = np.maximum.accumulate(df_cum)
        underwater = df_cum / running_max - 1
        drawdowns = []
        for _ in range(top):
            peak, valley, recovery = Drawdown.get_max_drawdown_underwater(underwater)
            # Slice out draw-down period
            if not pd.isnull(recovery):
                underwater.drop(underwater[peak:recovery].index[1:-1], inplace=True)
            else:
                # drawdown has not ended yet
                underwater = underwater.loc[:peak]

            drawdowns.append((peak, valley, recovery))
            if (len(returns) == 0) or (len(underwater) == 0) or (np.min(underwater) == 0):
                break

        return drawdowns

    @staticmethod
    def gen_drawdown_table(returns: pd.Series, top: int=10):
        """
        Places top drawdowns in a table.

        Parameters
        ----------
        returns : pd.Series
            Daily returns of the strategy, noncumulative.
            - See full explanation in tears.create_full_tear_sheet.
        top : int, optional
            The amount of top drawdowns to find (default 10).

        Returns
        -------
        df_drawdowns : pd.DataFrame
            Information about top drawdowns.
        """

        if not isinstance(returns, pd.Series):
            print(f'returns need to be a pandas Series')
            return None


        df_cum = ep.cum_returns(returns, 1.0)
        drawdown_periods = Drawdown.get_top_drawdowns(returns, top=top)
        df_drawdowns = pd.DataFrame(
            index=list(range(len(drawdown_periods))),
            columns=[
                "Net drawdown in %",
                "Peak date",
                "Valley date",
                "Recovery date",
                "Duration",
            ],
        )

        for i, (peak, valley, recovery) in enumerate(drawdown_periods):
            if pd.isnull(recovery):
                df_drawdowns.loc[i, "Duration"] = np.nan
            else:
                df_drawdowns.loc[i, "Duration"] = len(
                    pd.date_range(peak, recovery, freq="B")
                )
            df_drawdowns.loc[i, "Peak date"] = peak.strftime("%Y-%m-%d")
            df_drawdowns.loc[i, "Valley date"] = valley.strftime("%Y-%m-%d")
            if isinstance(recovery, float):
                df_drawdowns.loc[i, "Recovery date"] = recovery
            else:
                df_drawdowns.loc[i, "Recovery date"] = recovery.strftime(
                    "%Y-%m-%d"
                )
            df_drawdowns.loc[i, "Net drawdown in %"] = (
                (df_cum.loc[peak] - df_cum.loc[valley]) / df_cum.loc[peak]
            ) * 100

        df_drawdowns["Peak date"] = pd.to_datetime(df_drawdowns["Peak date"]).dt.date
        df_drawdowns["Valley date"] = pd.to_datetime(df_drawdowns["Valley date"]).dt.date
        df_drawdowns["Recovery date"] = pd.to_datetime(df_drawdowns["Recovery date"]).dt.date

        return df_drawdowns     

MetricRegistry.register(MaxDrawdown())
MetricRegistry.register(CalmarRatio())
MetricRegistry.register(MaxDrawdownPeriod())
