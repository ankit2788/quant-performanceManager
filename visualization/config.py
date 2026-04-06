"""
Global visualization configuration.

This module should be imported ONCE at the application entry point.
"""

import matplotlib.pyplot as plt
import seaborn as sns
from ..core.config import sampleplotsConfig, PlotsConfig

# Optional imports (only if installed)
try:
    import cufflinks as cf
    from plotly.offline import init_notebook_mode
    _PLOTLY_AVAILABLE = True
except ImportError:
    _PLOTLY_AVAILABLE = False



def setup_visualization(plotConfig: PlotsConfig = sampleplotsConfig):
    """
    Initialize global visualization settings.

    Example:
    --------
    from performanceManager.visualization.config import setup_visualization
    setup_visualization()
    """


    # Seaborn
    sns.set_style(plotConfig.setup.seaborn_style)

    # Matplotlib
    try:
        plt.style.use(plotConfig.setup.matplotlib_style)
    except OSError:
        print("Using default plotting setup...")
        # fallback if style not available
        plt.style.use("default")

    # Plotly / Cufflinks
    if _PLOTLY_AVAILABLE and plotConfig.setup.plotly_offline:
        cf.go_offline()

        if plotConfig.setup.notebook_mode:
            try:
                init_notebook_mode(connected=True)
            except Exception:
                # Safe fallback (e.g. script mode)
                pass