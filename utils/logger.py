import logging
from pathlib import Path

def setup_logger(log_file: str) -> logging.Logger:
    if not isinstance(log_file, str) or not log_file.strip():
        raise ValueError("log_file must be a non-empty string.")
        
    logger = logging.getLogger("mlops_pipeline")
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers to prevent duplicate logging during tests
    if logger.hasHandlers():
        logger.handlers.clear()
        
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    path = Path(log_file)
    if path.parent and not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        
    file_handler = logging.FileHandler(str(path))
    file_handler.setFormatter(formatter)
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
