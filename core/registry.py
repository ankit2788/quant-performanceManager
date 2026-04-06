# core/registry.py

from typing import Dict
from .base import BaseMetric, BaseCrossMetric


class MetricRegistry:
    """
    Registry for single-portfolio metrics.
    Stores instances of BaseMetric.
    """

    _registry: Dict[str, BaseMetric] = {}

    @classmethod
    def register(cls, metric: BaseMetric):
        """
        Register a metric instance.
        
        Parameters:
        -----------
        metric : BaseMetric
            An instance of a metric (must have a 'name' attribute).
        """
        if not isinstance(metric, BaseMetric):
            raise TypeError("Only BaseMetric instances can be registered.")
        cls._registry[metric.name] = metric

    @classmethod
    def get(cls, name: str) -> BaseMetric:
        """
        Retrieve a registered metric by name.
        """

        if name not in cls._registry:
            raise ValueError(f"Metric '{name}' not registered.")
        return cls._registry[name]

    @classmethod
    def list_metrics(cls):
        return list(cls._registry.keys())


class CrossMetricRegistry:
    """
    Registry for cross-portfolio analytics metrics.
    Stores instances of BaseCrossMetric.
    """
    _registry: Dict[str, BaseCrossMetric] = {}

    @classmethod
    def register(cls, metric: BaseCrossMetric):
        """
        Register a cross-portfolio metric instance.
        
        Parameters:
        -----------
        metric : BaseCrossMetric
            An instance of a cross metric (must have a 'name' attribute).
        """
        if not isinstance(metric, BaseCrossMetric):
            raise TypeError("Only BaseCrossMetric instances can be registered.")
        cls._registry[metric.name] = metric

    @classmethod
    def get(cls, name: str) -> BaseCrossMetric:
        """
        Retrieve a registered cross metric by name.
        """
        if name not in cls._registry:
            raise ValueError(f"Cross metric '{name}' not registered.")
        return cls._registry[name]

    @classmethod
    def list_metrics(cls):
        """
        List all registered cross metric names.
        """
        return list(cls._registry.keys())