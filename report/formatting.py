# report/formatting.py

import pandas as pd
from typing import Optional, Any, Dict, Union
from ..core.config import performanceConfig

# Default display settings for metrics not explicitly configured
DEFAULT_DISPLAY = {
    'as_percentage': performanceConfig.metrics.default_display["as_percentage"],
    'decimal_places': performanceConfig.metrics.default_display["decimal_places"],
}
pd.set_option('display.precision', DEFAULT_DISPLAY["decimal_places"])


def to_percent(df: pd.DataFrame, decimals: int = 2) -> pd.DataFrame:
    return df.applymap(
        lambda x: f"{round(x * 100, decimals)}%"
        if pd.notnull(x)
        else ""
    )


def round_values(df: pd.DataFrame, decimals: int = 4) -> pd.DataFrame:
    return df.round(decimals)






def _get_metric_config(metric_name: str) -> Dict[str, Any]:
    """
    Retrieve the configuration for a given metric from performanceConfig.metrics.keys.
    Returns a dictionary with keys: name, as_percentage, decimal_places.
    If the metric is not found, returns default values.
    """
    metric_config = performanceConfig.metrics.keys.get(metric_name, {})
    _thisconfig = {
        'name': metric_config.get("name", metric_name) ,
        'as_percentage': metric_config.get("as_percentage", DEFAULT_DISPLAY['as_percentage']),
        'decimal_places': metric_config.get("decimal_places", DEFAULT_DISPLAY['decimal_places']),
        }
    
    return _thisconfig


def format_metric_name(metric_name: str, **kwargs) -> str:
    """
    Return a display name for the metric, using config templates if available.
    """
    config = _get_metric_config(metric_name)
    name_template = config['name']

    kwargs = kwargs.copy()  # avoid mutating original

    if 'confidence' in kwargs:
        kwargs['confidence'] = f"{kwargs['confidence'] * 100:.0f}"

    try:
        return name_template.format(**kwargs)

    except (KeyError, AttributeError):
        # If template requires a kwarg that's missing, or name is not a template,
        # return as-is
        return name_template


def format_metric_value(metric_name: str, value: float, as_str = True, **kwargs) -> Union[str, float]:
    """
    Format a single metric value according to config (percentage, decimals).
    """
    if pd.isna(value):
        return "—"
    config = _get_metric_config(metric_name)
    as_pct = config['as_percentage']
    decimals = config['decimal_places']
    
    if isinstance(value, str):
        return value

    if as_str:
        if as_pct:
            formatted = f"{value * 100:.{decimals}f}%"
        else:
            formatted = f"{value:.{decimals}f}"
    else:
        formatted = value

    return formatted


def format_results_table(results: pd.DataFrame, **kwargs) -> pd.DataFrame:
    """
    Format a results DataFrame (metrics as index, portfolios as columns).
    """
    formatted = results.copy()

    # Rename index (metric names)
    new_index = []
    for metric_name in formatted.index:
        new_name = format_metric_name(metric_name, **kwargs)
        new_index.append(new_name)
    formatted.index = new_index

    # Format each cell
    for col in formatted.columns:
        for idx in formatted.index:
            # Need original metric name for formatting config
            orig_metric_name = results.index[formatted.index.get_loc(idx)]
            value = formatted.loc[idx, col]
            formatted.loc[idx, col] = format_metric_value(orig_metric_name, value,  **kwargs)

    return formatted

def format_period_results_table(results: pd.DataFrame, **kwargs) -> pd.DataFrame:
    """
    Format a results DataFrame (periods as index, metrics as columns).

    Assumes columns are metric names, index is periods (e.g. 'Jan 2022', etc.)
    """
    formatted = results.copy()

    # Format column names (metric names)
    new_columns = []
    for metric_name in formatted.columns:
        new_name = format_metric_name(metric_name, **kwargs)
        new_columns.append(new_name)
    formatted.columns = new_columns
    

    # Format each cell in the DataFrame
    for col in formatted.columns:
        # Find original metric name before renaming
        orig_metric_name = results.columns[formatted.columns.get_loc(col)]
        for idx in formatted.index:
            value = formatted.loc[idx, col]
            formatted.loc[idx, col] = format_metric_value(orig_metric_name, value, as_str = False,  **kwargs)

    return formatted



