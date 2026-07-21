"""
Main execution script for the MLOps pipeline.
"""
import argparse
import logging
import json
import time
import sys
import numpy as np
from typing import Dict, Any

from utils.logger import setup_logger
from utils.config_loader import load_config, ConfigurationError
from utils.validator import validate_config_values, load_and_validate_data, ValidationError
from utils.processor import compute_rolling_mean, generate_signals, ProcessingError
from utils.metrics import compute_metrics, write_metrics

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the MLOps trading signal pipeline.")
    parser.add_argument("--input", type=str, required=True, help="Path to input CSV data file.")
    parser.add_argument("--config", type=str, required=True, help="Path to configuration YAML file.")
    parser.add_argument("--output", type=str, required=True, help="Path to output metrics JSON file.")
    parser.add_argument("--log-file", type=str, required=True, help="Path to the log file.")
    return parser.parse_args()

def main() -> int:
    args = parse_args()
    start_time = time.time()
    
    metrics: Dict[str, Any] = {
        "version": "v1",
        "status": "error",
        "error_message": "Unknown initialization error."
    }
    
    try:
        logger = setup_logger(args.log_file)
        logger.info("Starting MLOps pipeline execution.")
        logger.info(f"CLI Arguments: {vars(args)}")
        
        config = load_config(args.config, logger)
        validate_config_values(config, logger)
        
        close_column = config.get("data", {}).get("close_column", "close")
        window = config.get("processing", {}).get("rolling_window", 20)
        seed = config.get("processing", {}).get("random_seed", 42)
        
        np.random.seed(seed)
        logger.info(f"Numpy random seed set to {seed}.")
        
        df = load_and_validate_data(args.input, close_column, logger)
        
        df["rolling_mean"] = compute_rolling_mean(df, close_column, window, logger)
        df_clean = df.dropna(subset=["rolling_mean"]).copy()
        
        if df_clean.empty:
            raise ProcessingError("Dataset is empty after dropping NaN values from the rolling window.")
            
        df_clean["signal"] = generate_signals(df_clean, close_column, "rolling_mean", logger)
        
        computed = compute_metrics(df_clean["signal"], len(df), seed, logger)
        metrics = {
            "version": computed["version"],
            "rows_processed": computed["rows_processed"],
            "metric": computed["metric"],
            "value": computed["value"],
            "seed": computed["seed"],
            "status": "success"
        }
        
        logger.info("Pipeline execution completed successfully.")
        return 0
        
    except (ConfigurationError, ValidationError, ProcessingError) as e:
        error_msg = f"Pipeline Domain Error: {str(e)}"
        if 'logger' in locals():
            logger.error(error_msg)
        metrics["status"] = "error"
        metrics["error_message"] = error_msg
        return 1
        
    except Exception as e:
        error_msg = f"Unexpected Critical Error: {str(e)}"
        if 'logger' in locals():
            logger.exception("A critical unhandled exception occurred.")
        metrics["status"] = "error"
        metrics["error_message"] = error_msg
        return 1
        
    finally:
        latency_ms = int((time.time() - start_time) * 1000)
        if metrics.get("status") == "success":
            metrics["latency_ms"] = latency_ms
        
        if 'logger' not in locals():
            logger = logging.getLogger("failsafe")
            logger.addHandler(logging.NullHandler())
            
        write_metrics(metrics, args.output, logger)
        print(json.dumps(metrics, indent=4))

if __name__ == "__main__":
    sys.exit(main())
