import pandas as pd
from typing import Tuple, Optional
from utils.file_utils import load_csv_file, validate_dataframe
from utils.date_utils import parse_date_column, infer_frequency, validate_date_continuity, prepare_date_index
from utils.logger import setup_logger

logger = setup_logger(__name__)


class DataService:
    """Service for loading and validating time series data"""
    
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.frequency: Optional[str] = None
        self.date_column: str = 'Date'
        self.target_column: str = 'Quantité_vendue'
    
    def load_and_validate(self,
                         file_path: str,
                         date_column: str = 'Date',
                         target_column: str = 'Quantité_vendue',
                         encoding: Optional[str] = None,
                         delimiter: Optional[str] = None) -> Tuple[pd.DataFrame, dict]:
        """
        Load CSV file and validate structure
        
        Args:
            file_path: Path to CSV file
            date_column: Name of date column
            target_column: Name of target column
            encoding: File encoding (auto-detect if None)
            delimiter: CSV delimiter (auto-detect if None)
        
        Returns:
            Tuple of (validated_dataframe, metadata_dict)
        
        Raises:
            ValueError: If validation fails
        """
        try:
            logger.info(f"Loading data from {file_path}")
            
            # Store column names
            self.date_column = date_column
            self.target_column = target_column
            
            # Load CSV
            df = load_csv_file(file_path, encoding=encoding, delimiter=delimiter)
            
            # Validate structure
            is_valid, error_msg = validate_dataframe(df, date_column, target_column)
            if not is_valid:
                raise ValueError(error_msg)
            
            # Parse dates
            df = parse_date_column(df, date_column)
            
            # Infer frequency
            self.frequency = infer_frequency(df, date_column)
            
            # Check date continuity
            is_continuous, warning = validate_date_continuity(df, date_column, self.frequency)
            if not is_continuous:
                raise ValueError(f"Date validation failed: {warning}")
            
            # Prepare with date index
            df = prepare_date_index(df, date_column)
            
            # Store data
            self.data = df
            
            # Create metadata
            metadata = {
                'rows': len(df),
                'columns': list(df.columns),
                'frequency': self.frequency,
                'date_range': {
                    'start': str(df.index.min()),
                    'end': str(df.index.max())
                },
                'target_column': target_column,
                'target_stats': {
                    'mean': float(df[target_column].mean()),
                    'std': float(df[target_column].std()),
                    'min': float(df[target_column].min()),
                    'max': float(df[target_column].max()),
                    'median': float(df[target_column].median())
                }
            }
            
            if warning:
                metadata['warnings'] = [warning]
            
            logger.info(f"Data loaded successfully: {metadata['rows']} rows, frequency={self.frequency}")
            
            return df, metadata
        
        except Exception as e:
            logger.error(f"Data loading failed: {e}")
            raise
    
    def get_column_suggestions(self, df: pd.DataFrame) -> dict:
        """
        Suggest date and target columns if not specified
        
        Args:
            df: Input DataFrame
        
        Returns:
            Dictionary with column suggestions
        """
        suggestions = {
            'date_columns': [],
            'numeric_columns': []
        }
        
        # Find potential date columns
        for col in df.columns:
            try:
                pd.to_datetime(df[col])
                suggestions['date_columns'].append(col)
            except Exception:
                pass
        
        # Find numeric columns
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                suggestions['numeric_columns'].append(col)
        
        return suggestions
    
    def get_data_summary(self) -> dict:
        """
        Get summary statistics of loaded data
        
        Returns:
            Dictionary with summary statistics
        """
        if self.data is None:
            return {}
        
        return {
            'shape': self.data.shape,
            'columns': list(self.data.columns),
            'date_range': {
                'start': str(self.data.index.min()),
                'end': str(self.data.index.max())
            },
            'missing_values': self.data.isnull().sum().to_dict(),
            'descriptive_stats': self.data.describe().to_dict()
        }
