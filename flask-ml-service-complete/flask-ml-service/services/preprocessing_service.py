import pandas as pd
from typing import Tuple
from darts import TimeSeries
from utils.logger import setup_logger

logger = setup_logger(__name__)


class PreprocessingService:
    """Service for data preprocessing and normalization"""
    
    def __init__(self):
        self.series_mean: float = 0.0
        self.series_std: float = 1.0
    
    def preprocess_and_normalize(self,
                                 df: pd.DataFrame,
                                 target_column: str = 'Quantité_vendue') -> Tuple[pd.DataFrame, float, float]:
        """
        Preprocess and normalize data using Z-score normalization
        
        This matches the exact implementation from your notebook:
        - Calculate mean and std of target column
        - Normalize: (value - mean) / std
        - Store mean and std for later denormalization
        
        Args:
            df: Input DataFrame with date index
            target_column: Name of target column
        
        Returns:
            Tuple of (normalized_df, series_mean, series_std)
        """
        try:
            logger.info("Starting data preprocessing and normalization")
            
            # Make a copy to avoid modifying original
            processed_df = df.copy()
            
            # Calculate statistics BEFORE normalization
            self.series_mean = float(processed_df[target_column].mean())
            self.series_std = float(processed_df[target_column].std())
            
            logger.info(f"Original data - Mean: {self.series_mean:.2f}, Std: {self.series_std:.2f}")
            
            # Z-score normalization
            processed_df[target_column] = (
                (processed_df[target_column] - self.series_mean) / self.series_std
            )
            
            # Verify normalization
            normalized_mean = processed_df[target_column].mean()
            normalized_std = processed_df[target_column].std()
            logger.info(f"Normalized data - Mean: {normalized_mean:.4f}, Std: {normalized_std:.4f}")
            
            return processed_df, self.series_mean, self.series_std
        
        except Exception as e:
            logger.error(f"Preprocessing failed: {e}")
            raise
    
    def convert_to_timeseries(self,
                             df: pd.DataFrame,
                             value_col: str = 'Quantité_vendue',
                             freq: str = 'M') -> TimeSeries:
        """
        Convert pandas DataFrame to Darts TimeSeries
        
        Args:
            df: DataFrame with date index
            value_col: Column to convert to time series
            freq: Frequency string ('M' for monthly)
        
        Returns:
            Darts TimeSeries object
        """
        try:
            logger.info(f"Converting to TimeSeries with frequency={freq}")
            
            # Ensure index is datetime
            if not isinstance(df.index, pd.DatetimeIndex):
                raise ValueError("DataFrame must have DatetimeIndex")
            
            # Create TimeSeries
            ts = TimeSeries.from_dataframe(
                df,
                value_cols=value_col,
                freq=freq
            )
            
            logger.info(f"TimeSeries created: length={len(ts)}, frequency={ts.freq}")
            
            return ts
        
        except Exception as e:
            logger.error(f"TimeSeries conversion failed: {e}")
            raise
    
    def denormalize(self, values: pd.Series) -> pd.Series:
        """
        Denormalize values back to original scale
        
        Args:
            values: Normalized values
        
        Returns:
            Denormalized values
        """
        return (values * self.series_std) + self.series_mean
    
    def check_data_quality(self, df: pd.DataFrame, target_column: str) -> dict:
        """
        Check data quality and report issues
        
        Args:
            df: Input DataFrame
            target_column: Target column name
        
        Returns:
            Dictionary with quality metrics
        """
        quality = {
            'missing_values': int(df[target_column].isna().sum()),
            'zeros': int((df[target_column] == 0).sum()),
            'negatives': int((df[target_column] < 0).sum()),
            'outliers': 0,
            'issues': []
        }
        
        # Detect outliers using IQR method
        Q1 = df[target_column].quantile(0.25)
        Q3 = df[target_column].quantile(0.75)
        IQR = Q3 - Q1
        outlier_mask = (df[target_column] < (Q1 - 1.5 * IQR)) | (df[target_column] > (Q3 + 1.5 * IQR))
        quality['outliers'] = int(outlier_mask.sum())
        
        # Report issues
        if quality['missing_values'] > 0:
            quality['issues'].append(f"{quality['missing_values']} missing values found")
        
        if quality['zeros'] > len(df) * 0.1:  # More than 10% zeros
            quality['issues'].append(f"High number of zero values: {quality['zeros']}")
        
        if quality['negatives'] > 0:
            quality['issues'].append(f"{quality['negatives']} negative values found (sales should be positive)")
        
        if quality['outliers'] > 0:
            quality['issues'].append(f"{quality['outliers']} potential outliers detected")
        
        logger.info(f"Data quality check: {len(quality['issues'])} issues found")
        
        return quality
    
    def handle_missing_values(self,
                             df: pd.DataFrame,
                             target_column: str,
                             method: str = 'interpolate') -> pd.DataFrame:
        """
        Handle missing values in target column
        
        Args:
            df: Input DataFrame
            target_column: Target column name
            method: Method to handle missing values ('interpolate', 'forward_fill', 'backward_fill', 'mean')
        
        Returns:
            DataFrame with handled missing values
        """
        df_copy = df.copy()
        missing_count = df_copy[target_column].isna().sum()
        
        if missing_count == 0:
            return df_copy
        
        logger.warning(f"Handling {missing_count} missing values using method: {method}")
        
        if method == 'interpolate':
            df_copy[target_column] = df_copy[target_column].interpolate(method='linear')
        elif method == 'forward_fill':
            df_copy[target_column] = df_copy[target_column].fillna(method='ffill')
        elif method == 'backward_fill':
            df_copy[target_column] = df_copy[target_column].fillna(method='bfill')
        elif method == 'mean':
            df_copy[target_column] = df_copy[target_column].fillna(df_copy[target_column].mean())
        else:
            raise ValueError(f"Unknown method: {method}")
        
        return df_copy
