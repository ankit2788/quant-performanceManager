from dataclasses import dataclass
from pathlib import Path
import yaml
from typing import List, Dict, Any, Union



# -------------------------
# Sub Config Sections
# -------------------------

@dataclass(frozen=True)
class CalendarConfig:
    trading_days: int
    months_per_year: int
    weeks_per_year: int
    quarters_per_year: int


@dataclass(frozen=True)
class MetricsConfig:
    default_display: dict
    keys: dict
    default_summary_metrics: list
    default_risk_metrics: list
    default_periodic_summary_metrics: list

@dataclass(frozen=True)
class CrossAnalyticsConfig:
    keys: dict
    default_analytics: list



@dataclass(frozen=True)
class PerformanceConfig:
    calendar: CalendarConfig
    metrics: MetricsConfig
    cross_analytics: CrossAnalyticsConfig
    

# ------ for Plots
@dataclass(frozen=True)
class PlotsSetup:
    seaborn_style: str = "white"
    matplotlib_style: str = "seaborn-dark-palette"
    plotly_offline: bool = True
    notebook_mode: bool = True
    template: str = "white"


@dataclass(frozen=True)
class DimensionsConfig:
    default_dim: Dict[str, int]
    timeseries: Dict[str, int]
    heatmap: Dict[str, int]

@dataclass(frozen=True)
class DrawdownConfig:
    show_drawdown: bool = True
    drawdown_periods: int = 5

@dataclass(frozen=True)
class ShowGridConfig:
    xaxis: bool
    yaxis: bool


@dataclass(frozen=True)
class LegendConfig:
    orientation: str
    x: float
    y: float
    showLegend: bool = True


@dataclass(frozen=True)
class LinesConfig:
    hline: Dict[str, str]
    vline: Dict[str, str]

@dataclass(frozen=True)
class RangeSliderConfig:
    visible: bool
    thickness: float


@dataclass(frozen=True)
class RangeSelectorConfig:
    visible: bool
    buttons: List[Dict[str, Any]]


@dataclass(frozen=True)
class ColorsConfig:
    line_palette: List[str]
    benchmark_color: str
    drawdown: Dict[str, Any]


@dataclass(frozen=True)
class HeatmapConfig:
    colorscale: str
    reverse_scale: bool
    showscale: bool


@dataclass(frozen=True)
class PlotsConfig:
    setup: PlotsSetup
    drawdowns: DrawdownConfig
    dimensions: DimensionsConfig
    showgrid: ShowGridConfig
    legend: LegendConfig
    rangeslider: RangeSliderConfig
    rangeselector: RangeSelectorConfig
    colors: ColorsConfig
    heatmap: HeatmapConfig
    lines: LinesConfig

    



# -------------------------
# Loader
# -------------------------

def load_perf_config(path: Union[str, Path]) -> PerformanceConfig:
    path = Path(path)

    with open(path, "r") as f:
        raw = yaml.safe_load(f)

    calendar = CalendarConfig(**raw["calendar"])
    metrics = MetricsConfig(**raw["metrics"])
    cross_analytics = CrossAnalyticsConfig(**raw["cross_analytics"])

    return PerformanceConfig(
        calendar=calendar,
        metrics=metrics,
        cross_analytics=cross_analytics)
        
    

def load_plots_config(path: Union[str, Path]) -> PlotsConfig:
    path = Path(path)

    with open(path, "r") as f:
        raw = yaml.safe_load(f)


    # -------------------------
    # PLOTS CONFIG
    # -------------------------
    plots_raw = raw["plots"]

    plots = PlotsConfig(
        setup= PlotsSetup(**plots_raw["setup"]),
        drawdowns=DrawdownConfig(**plots_raw["drawdown"]),
        lines=LinesConfig(**plots_raw["lines"]),
        dimensions=DimensionsConfig(**plots_raw["dimensions"]),
        showgrid=ShowGridConfig(**plots_raw["showgrid"]),
        legend=LegendConfig(**plots_raw["legend"]),
        rangeslider=RangeSliderConfig(**plots_raw["rangeslider"]),
        rangeselector=RangeSelectorConfig(**plots_raw["rangeselector"]),
        colors=ColorsConfig(**plots_raw["colors"]),
        heatmap=HeatmapConfig(**plots_raw["heatmap"]),
    )

    return plots




# -------------------------
# Singleton Instance
# -------------------------

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"
performanceConfig = load_perf_config(CONFIG_PATH)
sampleplotsConfig = load_plots_config(CONFIG_PATH)
