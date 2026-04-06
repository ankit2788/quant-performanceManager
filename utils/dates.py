import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Union, Optional, Tuple, List
from enum import Enum
import re

class DateFilterMode(Enum):
    """Filter modes for date selection"""
    RANGE = "range"
    LAST_N_YEARS = "last_n_years"
    LAST_N_MONTHS = "last_n_months"
    LAST_N_DAYS = "last_n_days"
    YEAR_TO_DATE = "year_to_date"
    QUARTER_TO_DATE = "quarter_to_date"
    MONTH_TO_DATE = "month_to_date"
    CUSTOM = "custom"

class DateFilter:
    """
    Advanced date filtering for DataFrames with DatetimeIndex
    
    Examples:
    ---------
    >>> df = pd.DataFrame(index=pd.date_range('2010-01-01', '2024-01-01', freq='D'))
    
    >>> # Filter last 3 years
    >>> filtered = DateFilter(df).last_n_years(3).apply()
    
    >>> # Filter from 2020-01-01 to 2023-12-31
    >>> filtered = DateFilter(df).set_range('2020-01-01', '2023-12-31').apply()
    
    >>> # Chain multiple filters
    >>> filtered = (DateFilter(df)
    ...             .set_end_date('2024-01-01')
    ...             .last_n_years(3)
    ...             .apply())
    
    >>> # Get year-to-date
    >>> filtered = DateFilter(df).year_to_date().apply()
    """
    
    def __init__(self, df: pd.DataFrame, date_format: str = '%Y-%m-%d'):
        """
        Initialize DateFilter
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with DatetimeIndex
        date_format : str
            Format for string date parsing
        """
        if not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("DataFrame must have DatetimeIndex")
        
        self.original_df = df
        self.date_format = date_format
        self.start_date = None
        self.end_date = None
        self.mode = DateFilterMode.CUSTOM
        self.n_value = None
        self.n_unit = None
        
    def _parse_date(self, date_input: Union[str, datetime, int, None]) -> Optional[datetime]:
        """Parse various date formats"""
        if date_input is None:
            return None
        elif isinstance(date_input, datetime):
            return date_input
        elif isinstance(date_input, str):
            return datetime.strptime(date_input, self.date_format)
        elif isinstance(date_input, int):
            # Handle different integer formats
            if 1900 <= date_input <= 2100:  # Year only
                return datetime(date_input, 1, 1)
            elif 10000 <= date_input <= 999999:  # YYYYMMDD
                return datetime.strptime(str(date_input), '%Y%m%d')
            else:
                raise ValueError(f"Ambiguous integer date: {date_input}")
        elif isinstance(date_input, pd.Timestamp):
            return date_input.to_pydatetime()
        else:
            raise ValueError(f"Unsupported date type: {type(date_input)}")
    
    def set_range(self, 
                  start_date: Union[str, datetime, int, None] = None,
                  end_date: Union[str, datetime, int, None] = None) -> 'DateFilter':
        """Set explicit date range"""
        self.start_date = self._parse_date(start_date) if start_date else None
        self.end_date = self._parse_date(end_date) if end_date else None
        self.mode = DateFilterMode.RANGE
        return self
    
    def set_start_date(self, start_date: Union[str, datetime, int]) -> 'DateFilter':
        """Set only start date (end date = latest)"""
        self.start_date = self._parse_date(start_date)
        self.end_date = None
        self.mode = DateFilterMode.CUSTOM
        return self
    
    def set_end_date(self, end_date: Union[str, datetime, int]) -> 'DateFilter':
        """Set only end date (start date = earliest)"""
        self.start_date = None
        self.end_date = self._parse_date(end_date)
        self.mode = DateFilterMode.CUSTOM
        return self
    
    def last_n_years(self, n: Union[int, float], end_date: Optional[Union[str, datetime]] = None) -> 'DateFilter':
        """Filter to last N years"""
        self.mode = DateFilterMode.LAST_N_YEARS
        self.n_value = n
        self.n_unit = 'years'
        if end_date:
            self.end_date = self._parse_date(end_date)
        return self
    
    def last_n_months(self, n: Union[int, float], end_date: Optional[Union[str, datetime]] = None) -> 'DateFilter':
        """Filter to last N months"""
        self.mode = DateFilterMode.LAST_N_MONTHS
        self.n_value = n
        self.n_unit = 'months'
        if end_date:
            self.end_date = self._parse_date(end_date)
        return self
    
    def last_n_days(self, n: Union[int, float], end_date: Optional[Union[str, datetime]] = None) -> 'DateFilter':
        """Filter to last N days"""
        self.mode = DateFilterMode.LAST_N_DAYS
        self.n_value = n
        self.n_unit = 'days'
        if end_date:
            self.end_date = self._parse_date(end_date)
        return self
    
    def year_to_date(self, end_date: Optional[Union[str, datetime]] = None) -> 'DateFilter':
        """Filter from start of year to specified/current date"""
        self.mode = DateFilterMode.YEAR_TO_DATE
        if end_date:
            self.end_date = self._parse_date(end_date)
        return self
    
    def quarter_to_date(self, end_date: Optional[Union[str, datetime]] = None) -> 'DateFilter':
        """Filter from start of quarter to specified/current date"""
        self.mode = DateFilterMode.QUARTER_TO_DATE
        if end_date:
            self.end_date = self._parse_date(end_date)
        return self
    
    def month_to_date(self, end_date: Optional[Union[str, datetime]] = None) -> 'DateFilter':
        """Filter from start of month to specified/current date"""
        self.mode = DateFilterMode.MONTH_TO_DATE
        if end_date:
            self.end_date = self._parse_date(end_date)
        return self
    
    def apply(self) -> pd.DataFrame:
        """
        Apply the date filter and return filtered DataFrame
        """
        # Get data date range
        data_start = self.original_df.index.min()
        data_end = self.original_df.index.max()
        
        # Determine effective end date
        if self.end_date is None:
            effective_end = data_end
        else:
            effective_end = min(self.end_date, data_end)
        
        # Calculate start date based on mode
        if self.mode == DateFilterMode.RANGE:
            if self.start_date is None:
                start = data_start
            else:
                start = max(self.start_date, data_start)
            end = effective_end
            
        elif self.mode in [DateFilterMode.LAST_N_YEARS, 
                          DateFilterMode.LAST_N_MONTHS, 
                          DateFilterMode.LAST_N_DAYS]:
            if self.n_unit == 'years':
                start = effective_end - pd.DateOffset(years=self.n_value)
            elif self.n_unit == 'months':
                start = effective_end - pd.DateOffset(months=self.n_value)
            else:  # days
                start = effective_end - pd.DateOffset(days=self.n_value)
            
            start = max(start, data_start)
            end = effective_end
            
        elif self.mode == DateFilterMode.YEAR_TO_DATE:
            start = datetime(effective_end.year, 1, 1)
            start = max(start, data_start)
            end = effective_end
            
        elif self.mode == DateFilterMode.QUARTER_TO_DATE:
            quarter = (effective_end.month - 1) // 3 + 1
            start = datetime(effective_end.year, (quarter - 1) * 3 + 1, 1)
            start = max(start, data_start)
            end = effective_end
            
        elif self.mode == DateFilterMode.MONTH_TO_DATE:
            start = datetime(effective_end.year, effective_end.month, 1)
            start = max(start, data_start)
            end = effective_end
            
        else:  # CUSTOM
            if self.start_date is None and self.end_date is None:
                return self.original_df  # No filter applied
            elif self.start_date is None:
                start = data_start
                end = effective_end
            elif self.end_date is None:
                start = max(self.start_date, data_start)
                end = data_end
            else:
                start = max(self.start_date, data_start)
                end = effective_end
        
        # Apply filter
        return self.original_df.loc[start:end].copy()
    
    def get_date_range(self) -> Tuple[datetime, datetime]:
        """Get the calculated date range without filtering"""
        filtered = self.apply()
        return filtered.index.min(), filtered.index.max()
    
    def summary(self) -> dict:
        """Get summary of filter applied"""
        filtered = self.apply()
        return {
            'mode': self.mode.value,
            'original_shape': self.original_df.shape,
            'filtered_shape': filtered.shape,
            'original_date_range': (self.original_df.index.min(), self.original_df.index.max()),
            'filtered_date_range': (filtered.index.min(), filtered.index.max()),
            'n_removed': len(self.original_df) - len(filtered),
            'pct_retained': len(filtered) / len(self.original_df) * 100
        }