import logging
import pandas as pd

class ProcessingError(Exception):
    pass

def compute_rolling_mean(df: pd.DataFrame, column: str, window: int, logger: logging.Logger) -> pd.Series:
    if not isinstance(df, pd.DataFrame):
        raise ValueError("df must be a pandas DataFrame.")
        
    try:
        rolling_mean = df[column].rolling(window=window).mean()
        logger.info(f"Computed rolling mean with window {window}.")
        return rolling_mean
    except Exception as e:
        raise ProcessingError(f"Error computing rolling mean: {str(e)}") from e

def generate_signals(df: pd.DataFrame, price_column: str, mean_column: str, logger: logging.Logger) -> pd.Series:
    if not isinstance(df, pd.DataFrame):
        raise ValueError("df must be a pandas DataFrame.")
        
    try:
        signals = (df[price_column] > df[mean_column]).astype(int)
        logger.info("Generated binary signals.")
        return signals
    except Exception as e:
        raise ProcessingError(f"Error generating signals: {str(e)}") from e
