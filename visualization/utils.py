import pandas as pd
import datetime
from typing import Dict
import plotly.graph_objects as go 

def filterData(portfolio: pd.Series, benchmark: pd.Series = None, 
                startDate: datetime.date = None, endDate: datetime.date = None, 
                priceCol: str = "Close",  **otherPorts) -> pd.DataFrame:


    """
    Filter data for required time period
    """
    # --------------------------------------------------------------------------------
    # Filter for specific dates
    startDate   = portfolio.index[0] if startDate is None else startDate
    endDate     = portfolio.index[-1] if endDate is None else endDate

    # filter the portfolios 
    portfolio = portfolio.loc[startDate: endDate]
    portfolio[priceCol] =  portfolio[priceCol]/portfolio[priceCol].iloc[0] * 100
    if benchmark is not None:
        benchmark = benchmark.loc[startDate: endDate]
        benchmark[priceCol] =  benchmark[priceCol]/benchmark[priceCol].iloc[0] * 100
    
    for port in otherPorts:
        otherPorts[port] = otherPorts[port].loc[startDate: endDate]
        otherPorts[port][priceCol] =  otherPorts[port][priceCol]/otherPorts[port][priceCol].iloc[0] * 100     

    output = {
        "Portfolio": portfolio,
        "Benchmark": benchmark
    }
    output.update({port: otherPorts[port] for port in otherPorts})

    output = pd.DataFrame(output)
    

    return output



def saveInteractive(fig , outputPath: str) -> None:
    """
    saves the raw HTML to a specific path
    Parameters
    ------
        fig: graph_objects.figure
        outputPath: where the html needs to be saved
    """


    dimensions = (1000,500)
    fig.update_xaxes(showgrid = False)
    fig.update_yaxes(showgrid = False)    
    fig.update_layout(
        {
            "paper_bgcolor": "rgba(0, 0, 0, 0)",
            "plot_bgcolor": "rgba(0, 0, 0, 0)",
            "width": dimensions[0], "height": dimensions[1],
        }
    )    

    fig.to_html(full_html = False, include_plotlyjs = "cdn")
    fig.write_html(outputPath, full_html = False, include_plotlyjs = "cdn")

    return    