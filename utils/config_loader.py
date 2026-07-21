import yaml
import logging
from pathlib import Path
from typing import Dict, Any

class ConfigurationError(Exception):
    pass

def load_config(config_path: str, logger: logging.Logger) -> Dict[str, Any]:
    if not isinstance(config_path, str) or not config_path.strip():
        raise ValueError("config_path must be a non-empty string.")
        
    path = Path(config_path)
    if not path.is_file():
        raise ConfigurationError(f"Configuration file not found: {config_path}")
        
    try:
        with open(path, "r", encoding="utf-8") as file:
            config = yaml.safe_load(file)
            
            if config is None:
                raise ConfigurationError("YAML file is completely empty.")
            if not isinstance(config, dict):
                raise ConfigurationError("YAML file must contain a top-level dictionary.")
                
            logger.info(f"Loaded configuration from {config_path}")
            return config
            
    except yaml.YAMLError as e:
        raise ConfigurationError(f"Invalid YAML format in {config_path}: {str(e)}") from e
    except Exception as e:
        raise ConfigurationError(f"Unexpected IO error reading config: {str(e)}") from e
