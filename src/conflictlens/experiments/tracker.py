import os
import json
import time
from typing import Dict, Any, List

from conflictlens.schemas import ExperimentRun, RetrievalResult, ResultRecord

class ExperimentTracker:
    """
    Records and stores reproducible experiment results.
    """
    
    def __init__(self, results_dir: str = "results"):
        self.results_dir = results_dir
        self.raw_dir = os.path.join(results_dir, "raw")
        self.metrics_dir = os.path.join(results_dir, "metrics")
        
        os.makedirs(self.raw_dir, exist_ok=True)
        os.makedirs(self.metrics_dir, exist_ok=True)
        
    def save_retrieval_results(self, run_info: ExperimentRun, results: List[RetrievalResult]) -> str:
        """
        Saves retrieval results in a reproducible JSON format.
        """
        summary = {
            "total_cases": len(results),
            "average_latency_ms": sum(r.latency_ms for r in results) / max(1, len(results))
        }
        
        record = ResultRecord(
            run_info=run_info,
            results=results,
            summary=summary
        )
        
        timestamp_str = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{run_info.experiment_id}_{timestamp_str}.json"
        filepath = os.path.join(self.raw_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(record.model_dump_json(indent=2))
            
        return filepath
