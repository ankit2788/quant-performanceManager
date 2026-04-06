# analytics/covariance.py

import pandas as pd
import numpy as np
from typing import Dict, Optional
from ..core.base import BaseCrossMetric, CrossAnalyticsContext
from ..core.registry import CrossMetricRegistry



class Covariance(BaseCrossMetric):
    """
    Compute covariance matrix between portfolios.
    
    Methods:
    - historical: Standard sample covariance
    - ewma: Exponentially weighted covariance
    - shrinkage: Ledoit-Wolf shrinkage
    """
    
    name = "covariance"

    def compute(self, returns, context, **kwargs):
        """
        Compute covariance matrix.
        
        Parameters:
        -----------
        returns : pd.DataFrame
            dataframe of returns
        context : CrossAnalyticsContext
            Context object
            
        Returns:
        --------
        pd.DataFrame : Covariance matrix
        """

        method = kwargs.get("method", "historical")

        if method.lower() == 'historical':
            return returns.cov()
        elif method.lower() == 'ewma':
            lambda_ = kwargs.get('lambda_', 0.94)
            return self._ewma_covariance(returns, lambda_)
        elif method.lower() == 'shrinkage':
            return self._shrinkage_covariance(returns)
        else:
            raise ValueError(f"Unknown covariance method: {method}")


    def _ewma_covariance(self, df: pd.DataFrame, lambda_: float) -> pd.DataFrame:
        """Compute exponentially weighted covariance."""
        # Calculate EWMA covariance using pandas ewm
        return df.ewm(span=2/(1-lambda_)-1).cov().iloc[-len(df.columns):]
    
    def _shrinkage_covariance(self, df: pd.DataFrame) -> pd.DataFrame:
        """Compute Ledoit-Wolf shrinkage covariance."""
        try:
            from sklearn.covariance import LedoitWolf
            lw = LedoitWolf().fit(df)
            return pd.DataFrame(
                lw.covariance_,
                index=df.columns,
                columns=df.columns
            )
        except ImportError:
            # Fallback to simple shrinkage
            return self._simple_shrinkage(df)
    
    def _simple_shrinkage(self, df: pd.DataFrame) -> pd.DataFrame:
        """Simple shrinkage towards diagonal variance matrix."""
        sample_cov = df.cov()
        target = np.diag(np.diag(sample_cov))
        
        # Simple shrinkage parameter
        n = len(df)
        p = len(df.columns)
        shrinkage = max(0, min(1, (p + 1) / (n + 1)))
        
        shrunk_cov = (1 - shrinkage) * sample_cov + shrinkage * target
        return pd.DataFrame(
            shrunk_cov,
            index=df.columns,
            columns=df.columns
        )        



CrossMetricRegistry.register(Covariance())