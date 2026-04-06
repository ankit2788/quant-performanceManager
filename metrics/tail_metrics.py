# metrics/tail_metrics.py

import numpy as np
import pandas as pd
from scipy.stats import norm
from typing import Union
from ..core.base import BaseMetric
from ..core.registry import MetricRegistry


# ==========================================================
# HISTORICAL VaR (HVaR)
# ==========================================================

class HistoricalVaR(BaseMetric):

    requires_benchmark = False
    name = "hist_var"

    def compute(self, returns, benchmark, context, **kwargs):
        confidence = kwargs.get("confidence", 0.95)
        
        return returns.quantile(1 - confidence)


class HistoricalCVaR(BaseMetric):

    requires_benchmark = False
    name = "hist_cvar"

    def compute(self, returns, benchmark, context, **kwargs):
        confidence = kwargs.get("confidence", 0.95)
        var = returns.quantile(1 - confidence)
        tail = returns[returns <= var]

        if len(tail) == 0:
            return np.nan

        return tail.mean()


# ==========================================================
# PARAMETRIC (Gaussian) VaR
# ==========================================================

class ParametricVaR(BaseMetric):

    requires_benchmark = False
    name = "param_var"

    def compute(self, returns, benchmark, context, **kwargs):

        confidence = kwargs.get("confidence", 0.95)
        horizon = kwargs.get("horizon", 1)
        
        mu = returns.mean()
        sigma = returns.std(ddof=1)

        # horizon scaling (sqrt time)
        mu_h = mu * horizon
        sigma_h = sigma * np.sqrt(horizon)

        z = norm.ppf(1 - confidence)

        return mu_h + z * sigma_h


class ParametricCVaR(BaseMetric):

    requires_benchmark = False
    name = "param_cvar"


    def compute(self, returns, benchmark, context, **kwargs):

        confidence = kwargs.get("confidence", 0.95)
        horizon = kwargs.get("horizon", 1)


        mu = returns.mean()
        sigma = returns.std(ddof=1)

        mu_h = mu * horizon
        sigma_h = sigma * np.sqrt(horizon)
        z = norm.ppf(1 - confidence)


        return mu_h - sigma_h * norm.pdf(z) / (1 - confidence)


# ==========================================================
# MONTE CARLO VaR
# ==========================================================

class MonteCarloVaR(BaseMetric):

    requires_benchmark = False
    name = "mc_var"


    def compute(self, returns, benchmark, context, **kwargs):

        confidence = kwargs.get("confidence", 0.95)
        horizon = kwargs.get("horizon", 1)
        simulations = kwargs.get("simulations", 10000)
        random_state = kwargs.get("random_state", None)


        if random_state is not None:
            np.random.seed(random_state)

        mu = returns.mean()
        sigma = returns.std(ddof=1)

        # simulate horizon returns
        sim = np.random.normal(
            loc=mu * horizon,
            scale=sigma * np.sqrt(horizon),
            size=simulations
        )

        return np.quantile(sim, 1 - confidence)


class MonteCarloCVaR(BaseMetric):

    requires_benchmark = False
    name = "mc_cvar"



    def compute(self, returns, benchmark, context, **kwargs):

        confidence = kwargs.get("confidence", 0.95)
        horizon = kwargs.get("horizon", 1)
        simulations = kwargs.get("simulations", 10000)
        random_state = kwargs.get("random_state", None)

        if random_state is not None:
            np.random.seed(random_state)

        mu = returns.mean()
        sigma = returns.std(ddof=1)

        sim = np.random.normal(
            loc=mu * horizon,
            scale=sigma * np.sqrt(horizon),
            size=simulations
        )

        var = np.quantile(sim, 1 - confidence)
        return sim[sim <= var].mean()


# ==========================================================
# DEFAULT REGISTRATION
# ==========================================================

MetricRegistry.register(HistoricalVaR())
MetricRegistry.register(HistoricalCVaR())
MetricRegistry.register(ParametricVaR())
MetricRegistry.register(ParametricCVaR())
MetricRegistry.register(MonteCarloVaR())
MetricRegistry.register(MonteCarloCVaR())
