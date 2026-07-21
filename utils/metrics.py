import json
import logging
from pathlib import Path
from typing import Dict, Any
import pandas as pd

def compute_metrics(signals: pd.Series, total_rows: int, seed: int, logger: logging.Logger) -> Dict[str, Any]:
    if not isinstance(signals, pd.Series):
        raise ValueError("signals must be a pandas Series.")
        
    try:
        if signals.empty:
            logger.warning("Empty signals provided.")
            return {
                "version": "v1",
                "rows_processed": total_rows,
                "metric": "signal_rate",
                "value": 0.0,
                "seed": seed
            }
            
        total_signals = len(signals)
        long_signals = int(signals.sum())
        
        metrics = {
            "version": "v1",
            "rows_processed": total_rows,
            "metric": "signal_rate",
            "value": round(long_signals / total_signals, 4) if total_signals > 0 else 0.0,
            "seed": seed
        }
        
        logger.info("Computed metrics successfully.")
        return metrics
    except Exception as e:
        logger.error(f"Error computing metrics: {str(e)}")
        raise ValueError(f"Failed to compute metrics: {str(e)}") from e

def write_metrics(metrics: Dict[str, Any], output_path: str, logger: logging.Logger) -> None:
    if not isinstance(metrics, dict):
        raise ValueError("metrics must be a dictionary.")
        
    try:
        path = Path(output_path)
        if path.parent and not path.parent.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            
        with open(path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=4)
            
        logger.info(f"Metrics written to {output_path}")
    except Exception as e:
        print(f"CRITICAL ERROR: Failed to write metrics to {output_path}. Error: {str(e)}")
        logger.error(f"Failed to write metrics to {output_path}: {str(e)}")
