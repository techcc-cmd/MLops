import logging
import pandas as pd
from pathlib import Path
from typing import Dict, Any

class ValidationError(Exception):
    pass

def validate_config_values(config: Dict[str, Any], logger: logging.Logger) -> None:
    if not isinstance(config, dict):
        raise ValueError("config must be a dictionary.")
        
    try:
        processing = config.get("processing", {})
        window = processing.get("rolling_window")
        if not isinstance(window, int) or window <= 0:
            raise ValidationError(f"Invalid rolling_window: {window}. Must be a positive integer.")
            
        seed = processing.get("random_seed")
        if not isinstance(seed, int) or seed < 0:
            raise ValidationError(f"Invalid random_seed: {seed}. Must be a non-negative integer.")
            
        data = config.get("data", {})
        if "close_column" not in data or not isinstance(data["close_column"], str):
            raise ValidationError("Missing or invalid 'close_column' in config data block.")
            
        logger.info("Configuration structure validated successfully.")
        
    except ValidationError:
        raise
    except Exception as e:
        raise ValidationError(f"Unexpected error during config validation: {str(e)}") from e

def load_and_validate_data(data_path: str, close_column: str, logger: logging.Logger) -> pd.DataFrame:
    if not isinstance(data_path, str) or not data_path.strip():
        raise ValueError("data_path must be a non-empty string.")
        
    path = Path(data_path)
    if not path.is_file():
        raise ValidationError(f"Data file not found: {data_path}")
        
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as e:
        raise ValidationError(f"Data file is completely empty: {data_path}") from e
    except Exception as e:
        raise ValidationError(f"Error reading CSV file {data_path}: {str(e)}") from e
        
    if df.empty:
        raise ValidationError(f"Data file contains no rows: {data_path}")
        
    if close_column not in df.columns:
        raise ValidationError(f"Required column '{close_column}' not found. Available columns: {list(df.columns)}")
        
    if not pd.api.types.is_numeric_dtype(df[close_column]):
        raise ValidationError(f"Column '{close_column}' must contain numeric data.")
        
    if not df.index.is_monotonic_increasing:
        logger.warning("Data index is not monotonically increasing. Rolling calculations may be inaccurate.")
        
    logger.info(f"Data loaded and validated. Shape: {df.shape}")
    return df
