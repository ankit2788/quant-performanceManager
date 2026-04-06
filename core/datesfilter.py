import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Union, Optional, Tuple, List, Literal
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


# Define predefined periods
class Period(str, Enum):
    """Predefined time periods for filtering"""
    LAST_1_MONTH = "1M"
    LAST_3_MONTHS = "3M"
    LAST_6_MONTHS = "6M"
    LAST_1_YEAR = "1Y"
    LAST_2_YEARS = "2Y"
    LAST_3_YEARS = "3Y"
    LAST_5_YEARS = "5Y"
    LAST_10_YEARS = "10Y"
    YEAR_TO_DATE = "YTD"
    QUARTER_TO_DATE = "QTD"
    MONTH_TO_DATE = "MTD"
    INCEPTION = "INCEPTION"
    CURRENT_YEAR = "CY"
    CURRENT_QUARTER = "CQ"
    CURRENT_MONTH = "CM"
    PREVIOUS_YEAR = "PY"
    PREVIOUS_QUARTER = "PQ"
    PREVIOUS_MONTH = "PM"

# Period to (value, unit) mapping
PERIOD_MAP = {
    Period.LAST_1_MONTH: (1, "months"),
    Period.LAST_3_MONTHS: (3, "months"),
    Period.LAST_6_MONTHS: (6, "months"),
    Period.LAST_1_YEAR: (1, "years"),
    Period.LAST_2_YEARS: (2, "years"),
    Period.LAST_3_YEARS: (3, "years"),
    Period.LAST_5_YEARS: (5, "years"),
    Period.LAST_10_YEARS: (10, "years"),
}



def filter_dataframe(
    df: pd.DataFrame,
    start_date: Optional[Union[str, datetime, int]] = None,
    end_date: Optional[Union[str, datetime, int]] = None,
    period: Optional[Union[str, Period]] = None,
    date_format: str = '%Y-%m-%d',
    inclusive: Literal['both', 'left', 'right'] = 'both',
    raise_error: bool = True
) -> pd.DataFrame:
    """
    Wrapper function to filter DataFrame with DatetimeIndex based on date ranges.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with DatetimeIndex to filter
    start_date : str, datetime, int, or None
        Start date for filtering. Can be:
        - String in date_format (e.g., '2020-01-01')
        - datetime object
        - int (interpreted as year, e.g., 2020 = Jan 1, 2020)
        - None (uses earliest date in data or period-based start)
    end_date : str, datetime, int, or None
        End date for filtering. Can be:
        - String in date_format
        - datetime object
        - int (interpreted as year, e.g., 2023 = Dec 31, 2023)
        - None (uses latest date in data or period-based end)
    period : str or Period, optional
        Predefined period for quick filtering. Options:
        - '1M', '3M', '6M' (last 1,3,6 months)
        - '1Y', '2Y', '3Y', '5Y', '10Y' (last 1,2,3,5,10 years)
        - 'YTD', 'QTD', 'MTD' (year/quarter/month to date)
        - 'CY', 'CQ', 'CM' (current year/quarter/month)
        - 'PY', 'PQ', 'PM' (previous year/quarter/month)
        - 'INCEPTION' (full data range)
    date_format : str
        Format for parsing string dates (default: '%Y-%m-%d')
    inclusive : {'both', 'left', 'right'}
        Include boundaries: 'both' (default), 'left', or 'right'
    raise_error : bool
        If True, raise errors; if False, return empty DataFrame on error
    
    Returns:
    --------
    pd.DataFrame : Filtered DataFrame
    
    Examples:
    ---------
    >>> # Filter last 3 years
    >>> filtered = filter_dataframe(df, period='3Y')
    
    >>> # Filter with custom date range
    >>> filtered = filter_dataframe(df, start_date='2020-01-01', end_date='2023-12-31')
    
    >>> # Filter from 2020 onwards
    >>> filtered = filter_dataframe(df, start_date=2020)
    
    >>> # Year to date
    >>> filtered = filter_dataframe(df, period='YTD')
    
    >>> # Combine period with end date
    >>> filtered = filter_dataframe(df, period='3Y', end_date='2023-12-31')
    
    >>> # Current year only
    >>> filtered = filter_dataframe(df, period='CY')
    """
    
    # Validate input DataFrame
    if not isinstance(df.index, pd.DatetimeIndex):
        if raise_error:
            raise ValueError("DataFrame must have DatetimeIndex")
        return pd.DataFrame()
    
    # If no filters provided, return original
    if start_date is None and end_date is None and period is None:
        return df.copy()
    
    try:
        # Convert period string to Period enum if needed
        if isinstance(period, str):
            try:
                period = Period(period.upper())
            except ValueError:
                if raise_error:
                    raise ValueError(f"Invalid period: {period}. Valid periods: {[p.value for p in Period]}")
                return pd.DataFrame()
        
        # Initialize DateFilter
        date_filter = DateFilter(df, date_format=date_format)
        
        # Apply period first (if provided)
        if period is not None:
            if period in PERIOD_MAP:
                # Last N months/years
                n, unit = PERIOD_MAP[period]
                if end_date:
                    date_filter.set_end_date(end_date)
                if unit == "years":
                    date_filter = date_filter.last_n_years(n)
                else:
                    date_filter = date_filter.last_n_months(n)
                    
            elif period == Period.YEAR_TO_DATE:
                date_filter = date_filter.year_to_date(end_date)
                
            elif period == Period.QUARTER_TO_DATE:
                date_filter = date_filter.quarter_to_date(end_date)
                
            elif period == Period.MONTH_TO_DATE:
                date_filter = date_filter.month_to_date(end_date)
                
            elif period == Period.INCEPTION:
                # Return full range
                pass
                
            elif period == Period.CURRENT_YEAR:
                # Current year (Jan 1 to today/end_date)
                today = datetime.now()
                year_start = datetime(today.year, 1, 1)
                date_filter.set_range(year_start, end_date or today)
                
            elif period == Period.CURRENT_QUARTER:
                # Current quarter
                today = datetime.now()
                quarter = (today.month - 1) // 3 + 1
                quarter_start = datetime(today.year, (quarter - 1) * 3 + 1, 1)
                date_filter.set_range(quarter_start, end_date or today)
                
            elif period == Period.CURRENT_MONTH:
                # Current month
                today = datetime.now()
                month_start = datetime(today.year, today.month, 1)
                date_filter.set_range(month_start, end_date or today)
                
            elif period == Period.PREVIOUS_YEAR:
                # Previous year
                today = datetime.now()
                prev_year = today.year - 1
                date_filter.set_range(
                    datetime(prev_year, 1, 1),
                    datetime(prev_year, 12, 31)
                )
                
            elif period == Period.PREVIOUS_QUARTER:
                # Previous quarter
                today = datetime.now()
                current_quarter = (today.month - 1) // 3 + 1
                
                if current_quarter == 1:
                    # Q4 of previous year
                    prev_year = today.year - 1
                    quarter_start = datetime(prev_year, 10, 1)
                    quarter_end = datetime(prev_year, 12, 31)
                else:
                    # Previous quarter of same year
                    prev_quarter_start_month = (current_quarter - 2) * 3 + 1
                    prev_quarter_end_month = (current_quarter - 1) * 3
                    quarter_start = datetime(today.year, prev_quarter_start_month, 1)
                    quarter_end = datetime(today.year, prev_quarter_end_month, 
                                         30 if prev_quarter_end_month in [4, 6, 9, 11] else 31)
                
                date_filter.set_range(quarter_start, quarter_end)
                
            elif period == Period.PREVIOUS_MONTH:
                # Previous month
                today = datetime.now()
                if today.month == 1:
                    # December of previous year
                    month_start = datetime(today.year - 1, 12, 1)
                    month_end = datetime(today.year - 1, 12, 31)
                else:
                    month_start = datetime(today.year, today.month - 1, 1)
                    month_end = datetime(today.year, today.month - 1, 
                                       30 if today.month - 1 in [4, 6, 9, 11] else 
                                       28 if today.month - 1 == 2 else 31)
                date_filter.set_range(month_start, month_end)
        
        # Apply explicit start/end dates (overrides period's dates if needed)
        if start_date is not None or end_date is not None:
            if start_date is not None and end_date is not None:
                date_filter.set_range(start_date, end_date)
            elif start_date is not None:
                date_filter.set_start_date(start_date)
            elif end_date is not None:
                date_filter.set_end_date(end_date)
        
        # Apply filter
        result = date_filter.apply()
        
        # Handle inclusive parameter
        if inclusive != 'both' and len(result) > 0:
            if inclusive == 'left':
                # Exclude end date
                result = result[result.index < result.index[-1]]
            elif inclusive == 'right':
                # Exclude start date
                result = result[result.index > result.index[0]]
        
        return result
        
    except Exception as e:
        if raise_error:
            raise e
        return pd.DataFrame()


def get_date_range_summary(df: pd.DataFrame, 
                          start_date=None, 
                          end_date=None, 
                          period=None) -> pd.DataFrame:
    """
    Get summary of date range without filtering
    
    Returns:
    --------
    dict with original and filtered date ranges
    """
    filtered = filter_dataframe(df, start_date, end_date, period)
    
    return filtered