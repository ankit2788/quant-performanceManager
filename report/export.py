# report/export.py

import pandas as pd
from typing import Dict


def to_excel(report: Dict[str, pd.DataFrame], path: str):

    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:

        for name, df in report.items():

            if isinstance(df, pd.DataFrame):
                df.to_excel(writer, sheet_name=name[:31])
