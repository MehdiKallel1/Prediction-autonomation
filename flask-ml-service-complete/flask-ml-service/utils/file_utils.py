import os
import pandas as pd
import chardet
from typing import Tuple, Optional, List
from config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


def allowed_file(filename: str) -> bool:
    """
    Check if file extension is allowed
    
    Args:
        filename: Name of the file
    
    Returns:
        True if allowed, False otherwise
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def detect_encoding(file_path: str) -> str:
    """
    Detect file encoding
    
    Args:
        file_path: Path to the file
    
    Returns:
        Detected encoding string
    """
    try:
        with open(file_path, 'rb') as f:
            result = chardet.detect(f.read(100000))  # Read first 100KB
            encoding = result['encoding']
            logger.info(f"Detected encoding: {encoding} (confidence: {result['confidence']})")
            return encoding if encoding else 'utf-8'
    except Exception as e:
        logger.warning(f"Encoding detection failed: {e}. Using utf-8")
        return 'utf-8'


def detect_delimiter(file_path: str, encoding: str) -> str:
    """
    Detect CSV delimiter
    
    Args:
        file_path: Path to the file
        encoding: File encoding
    
    Returns:
        Detected delimiter character
    """
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            first_line = f.readline()
            
        # Count occurrences of each delimiter
        delimiter_counts = {delim: first_line.count(delim) 
                           for delim in Config.SUPPORTED_DELIMITERS}
        
        # Return delimiter with highest count
        detected_delim = max(delimiter_counts, key=delimiter_counts.get)
        logger.info(f"Detected delimiter: '{detected_delim}'")
        return detected_delim
    except Exception as e:
        logger.warning(f"Delimiter detection failed: {e}. Using ','")
        return ','


def load_csv_file(file_path: str, 
                  encoding: Optional[str] = None,
                  delimiter: Optional[str] = None) -> pd.DataFrame:
    """
    Load CSV file with auto-detection of encoding and delimiter
    
    Args:
        file_path: Path to CSV file
        encoding: File encoding (auto-detect if None)
        delimiter: CSV delimiter (auto-detect if None)
    
    Returns:
        Pandas DataFrame
    
    Raises:
        ValueError: If file cannot be loaded
    """
    try:
        # Auto-detect encoding
        if encoding is None:
            encoding = detect_encoding(file_path)
        
        # Auto-detect delimiter
        if delimiter is None:
            delimiter = detect_delimiter(file_path, encoding)
        
        # Load CSV
        df = pd.read_csv(file_path, delimiter=delimiter, encoding=encoding)
        logger.info(f"Loaded CSV: {df.shape[0]} rows, {df.shape[1]} columns")
        
        return df
    
    except Exception as e:
        logger.error(f"Failed to load CSV file: {e}")
        raise ValueError(f"Could not load CSV file: {str(e)}")


def validate_dataframe(df: pd.DataFrame, 
                       date_column: str = 'Date',
                       target_column: str = 'Quantité_vendue') -> Tuple[bool, Optional[str]]:
    """
    Validate DataFrame structure and content
    
    Args:
        df: Input DataFrame
        date_column: Name of date column
        target_column: Name of target column
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if required columns exist
    if date_column not in df.columns:
        return False, f"Date column '{date_column}' not found in CSV"
    
    if target_column not in df.columns:
        return False, f"Target column '{target_column}' not found in CSV"
    
    # Check minimum data points
    if len(df) < Config.MIN_DATA_POINTS:
        return False, f"Insufficient data. Need at least {Config.MIN_DATA_POINTS} rows, got {len(df)}"
    
    # Check if target column is numeric
    try:
        pd.to_numeric(df[target_column], errors='raise')
    except Exception:
        return False, f"Target column '{target_column}' must contain only numeric values"
    
    # Check for missing values in target column
    missing_count = df[target_column].isna().sum()
    if missing_count > 0:
        return False, f"Target column contains {missing_count} missing values"
    
    # Check for negative values (sales should be positive)
    if (df[target_column] < 0).any():
        logger.warning("Target column contains negative values")
    
    logger.info("DataFrame validation passed")
    return True, None


def save_file(file, job_id: str) -> str:
    """
    Save uploaded file to storage
    
    Args:
        file: File object from request
        job_id: Unique job identifier
    
    Returns:
        Path to saved file
    
    Raises:
        ValueError: If file cannot be saved
    """
    try:
        # Create job-specific directory
        job_dir = os.path.join(Config.UPLOAD_FOLDER, job_id)
        os.makedirs(job_dir, exist_ok=True)
        
        # Generate filename
        filename = f"data_{job_id}.csv"
        file_path = os.path.join(job_dir, filename)
        
        # Save file
        file.save(file_path)
        logger.info(f"File saved: {file_path}")
        
        return file_path
    
    except Exception as e:
        logger.error(f"Failed to save file: {e}")
        raise ValueError(f"Could not save file: {str(e)}")


def cleanup_job_files(job_id: str):
    """
    Clean up files associated with a job
    
    Args:
        job_id: Job identifier
    """
    try:
        job_dir = os.path.join(Config.UPLOAD_FOLDER, job_id)
        if os.path.exists(job_dir):
            import shutil
            shutil.rmtree(job_dir)
            logger.info(f"Cleaned up files for job {job_id}")
    except Exception as e:
        logger.error(f"Failed to cleanup job files: {e}")


def get_file_info(file_path: str) -> dict:
    """
    Get information about a file
    
    Args:
        file_path: Path to file
    
    Returns:
        Dictionary with file information
    """
    try:
        stat = os.stat(file_path)
        return {
            'size_bytes': stat.st_size,
            'size_mb': round(stat.st_size / (1024 * 1024), 2),
            'created_at': stat.st_ctime,
            'modified_at': stat.st_mtime
        }
    except Exception as e:
        logger.error(f"Failed to get file info: {e}")
        return {}
