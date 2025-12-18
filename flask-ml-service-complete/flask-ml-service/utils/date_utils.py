import pandas as pd
from typing import Optional
from datetime import datetime
from dateutil import parser
from config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


def parse_date_column(df: pd.DataFrame, 
                      date_column: str = 'Date',
                      date_format: Optional[str] = None) -> pd.DataFrame:
    """
    Parse date column with various format attempts
    
    Args:
        df: Input DataFrame
        date_column: Name of date column
        date_format: Specific date format (auto-detect if None)
    
    Returns:
        DataFrame with parsed date column
    
    Raises:
        ValueError: If date parsing fails
    """
    try:
        # Try specified format first
        if date_format:
            df[date_column] = pd.to_datetime(df[date_column], format=date_format)
            logger.info(f"Parsed dates with format: {date_format}")
            return df
        
        # Try pandas default parsing
        try:
            df[date_column] = pd.to_datetime(df[date_column])
            logger.info("Parsed dates with pandas default parser")
            return df
        except Exception:
            pass
        
        # Try each supported format
        for fmt in Config.SUPPORTED_DATE_FORMATS:
            try:
                df[date_column] = pd.to_datetime(df[date_column], format=fmt)
                logger.info(f"Parsed dates with format: {fmt}")
                return df
            except Exception:
                continue
        
        # Last resort: try dateutil parser (slower but flexible)
        try:
            df[date_column] = df[date_column].apply(lambda x: parser.parse(str(x)))
            logger.info("Parsed dates with dateutil parser")
            return df
        except Exception:
            pass
        
        raise ValueError("Could not parse date column with any known format")
    
    except Exception as e:
        logger.error(f"Date parsing failed: {e}")
        raise ValueError(f"Failed to parse dates: {str(e)}")


def infer_frequency(df: pd.DataFrame, date_column: str = 'Date') -> str:
    """
    Infer time series frequency from dates
    
    Args:
        df: DataFrame with date column
        date_column: Name of date column
    
    Returns:
        Frequency string ('M', 'D', 'W', etc.)
    """
    try:
        # Ensure dates are sorted
        df_sorted = df.sort_values(date_column)
        dates = pd.DatetimeIndex(df_sorted[date_column])
        
        # Try to infer frequency
        freq = pd.infer_freq(dates)
        
        if freq:
            logger.info(f"Inferred frequency: {freq}")
            return freq
        
        # Manual detection if infer_freq fails
        date_diffs = dates.to_series().diff().dropna()
        median_diff = date_diffs.median()
        
        if median_diff <= pd.Timedelta(days=1):
            return 'D'  # Daily
        elif median_diff <= pd.Timedelta(days=7):
            return 'W'  # Weekly
        elif median_diff <= pd.Timedelta(days=31):
            return 'M'  # Monthly
        elif median_diff <= pd.Timedelta(days=92):
            return 'Q'  # Quarterly
        else:
            return 'Y'  # Yearly
        
    except Exception as e:
        logger.warning(f"Frequency inference failed: {e}. Defaulting to 'M' (monthly)")
        return 'M'


def validate_date_continuity(df: pd.DataFrame, 
                             date_column: str = 'Date',
                             frequency: str = 'M') -> tuple[bool, Optional[str]]:
    """
    Check if dates are continuous without large gaps
    
    Args:
        df: DataFrame with date column
        date_column: Name of date column
        frequency: Expected frequency
    
    Returns:
        Tuple of (is_valid, warning_message)
    """
    try:
        df_sorted = df.sort_values(date_column)
        dates = pd.DatetimeIndex(df_sorted[date_column])
        
        # Check for duplicates
        if dates.duplicated().any():
            return False, "Date column contains duplicate dates"
        
        # Check for large gaps
        date_diffs = dates.to_series().diff().dropna()
        
        # Define max acceptable gap based on frequency
        max_gaps = {
            'D': pd.Timedelta(days=7),    # Max 7 days gap
            'W': pd.Timedelta(days=30),   # Max 30 days gap
            'M': pd.Timedelta(days=90),   # Max 90 days gap
            'Q': pd.Timedelta(days=180),  # Max 180 days gap
            'Y': pd.Timedelta(days=730),  # Max 2 years gap
        }
        
        max_gap = max_gaps.get(frequency, pd.Timedelta(days=90))
        large_gaps = date_diffs[date_diffs > max_gap]
        
        if len(large_gaps) > 0:
            warning = f"Found {len(large_gaps)} large time gaps in data"
            logger.warning(warning)
            return True, warning  # Still valid but with warning
        
        logger.info("Date continuity check passed")
        return True, None
    
    except Exception as e:
        logger.error(f"Date validation failed: {e}")
        return False, str(e)


def prepare_date_index(df: pd.DataFrame, date_column: str = 'Date') -> pd.DataFrame:
    """
    Prepare DataFrame with date as index
    
    Args:
        df: Input DataFrame
        date_column: Name of date column
    
    Returns:
        DataFrame with date as index
    """
    try:
        # Make a copy
        df_prepared = df.copy()
        
        # Set date as index
        df_prepared = df_prepared.set_index(date_column)
        
        # Sort by date
        df_prepared = df_prepared.sort_index()
        
        logger.info("Date index prepared successfully")
        return df_prepared
    
    except Exception as e:
        logger.error(f"Failed to prepare date index: {e}")
        raise ValueError(f"Could not prepare date index: {str(e)}")
