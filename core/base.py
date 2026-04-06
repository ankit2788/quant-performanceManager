# core/base.py

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, Optional
import pandas as pd


@dataclass(frozen=True)
class PerformanceContext:
    """
    Immutable context passed to all metrics.
    """
    frequency: str
    ann_factor: int
    rf_rate: float
    return_type: str


@dataclass(frozen=True)
class CrossAnalyticsContext:
    """
    Context for cross-portfolio analytics.
    """
    frequency: str
    ann_factor: int
    window: Optional[int] = None
    min_periods: Optional[int] = None



class BaseMetric(ABC):
    """
    Base class for all metrics.
    All metrics must inherit from this.
    """

    name: str
    requires_benchmark: bool = False

    @abstractmethod
    def compute(
        self,
        returns: pd.Series,
        benchmark: Optional[pd.Series],
        context: PerformanceContext,
        **kwargs) -> float:
        pass





class BaseCrossMetric(ABC):
    """
    Base class for all cross-portfolio analytics.
    All cross-portfolio metrics must inherit from this.
    """

    name: str
    requires_benchmark: bool = False
    is_multivariate: bool = True

    @abstractmethod
    def compute(
        self,
        returns: pd.DataFrame,
        context: CrossAnalyticsContext,
        **kwargs
    ) -> Any:
        """
        Compute cross-portfolio metric.

        Parameters
        ----------
        returns : pd.DataFrame
            DataFrame with DatetimeIndex and columns representing different portfolios.
        context : CrossAnalyticsContext
            Context object with configuration (frequency, annualization factor, window, etc.)
        **kwargs
            Additional parameters specific to the metric (e.g., correlation method).

        Returns
        -------
        Any
            Result can be a DataFrame (e.g., correlation matrix), Series, or scalar.
        """
        pass
    

    def _ensure_dataframe(self, returns: pd.DataFrame) -> pd.DataFrame:
        """
        Validate and prepare the input DataFrame.
        Ensures it has a DatetimeIndex and at least two columns.
        """
        if not isinstance(returns.index, pd.DatetimeIndex):
            raise ValueError("Returns DataFrame must have a DatetimeIndex.")
        if returns.shape[1] < 2:
            raise ValueError("At least two portfolios are required for cross analytics.")
        return returns


class BaseRollingCrossMetric(BaseCrossMetric):
    """
    Base class for rolling cross-portfolio metrics.
    """

    def __init__(self, window: int, min_periods: Optional[int] = None):
        self.window = window
        self.min_periods = min_periods or window

    @abstractmethod
    def compute_rolling(
        self,
        returns: pd.DataFrame,
        context: CrossAnalyticsContext,
        **kwargs
    ) -> Any:
        """
        Compute rolling version of the metric.
        """
        pass

    def compute(
        self,
        returns: pd.DataFrame,
        context: CrossAnalyticsContext,
        **kwargs
    ) -> Any:
        """
        If context.window is provided, compute rolling; otherwise compute static.
        """
        if context.window is not None:
            # Rolling calculation uses the window from context, not the class window.
            # Typically you'd want to use the class window as default, but context can override.
            # We'll use class window if context.window is None, but here we check context.window.
            # This design allows both static and rolling through the same method.
            return self.compute_rolling(returns, context, **kwargs)
        else:
            return self._compute_static(returns, context, **kwargs)

    @abstractmethod
    def _compute_static(
        self,
        returns: pd.DataFrame,
        context: CrossAnalyticsContext,
        **kwargs
    ) -> Any:
        """Compute static (non-rolling) version of the metric."""
        pass