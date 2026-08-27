import os
import yaml
from typing import Dict, Any

class ExperimentConfig:
    """
    Configuration manager for experiments.
    """
    
    def __init__(self, config_dict: Dict[str, Any]):
        self._config = config_dict
        
    @classmethod
    def from_yaml(cls, file_path: str) -> "ExperimentConfig":
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Config file not found: {file_path}")
            
        with open(file_path, "r", encoding="utf-8") as f:
            config_dict = yaml.safe_load(f) or {}
            
        return cls(config_dict)
        
    @classmethod
    def default(cls) -> "ExperimentConfig":
        return cls({
            "experiment": {
                "id": "default_experiment",
                "seed": 42
            },
            "retrieval": {
                "chunk_size": 500,
                "chunk_overlap": 50,
                "embedder_model": "all-MiniLM-L6-v2",
                "top_k": 5
            }
        })
        
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get nested config value using dot notation (e.g. 'retrieval.chunk_size')
        """
        keys = key_path.split('.')
        val = self._config
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return default
        return val

    def to_dict(self) -> Dict[str, Any]:
        return self._config
