import json
import os
from typing import List

from conflictlens.schemas import ExperimentCase, Document

class BenchmarkLoader:
    """
    Loads experiment cases from JSON/JSONL formats.
    """
    
    @staticmethod
    def load_json(file_path: str) -> List[ExperimentCase]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Benchmark file not found: {file_path}")
            
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        cases = []
        for item in data:
            # Parse documents if they are nested dicts
            docs = []
            for doc_data in item.get("documents", []):
                if isinstance(doc_data, dict):
                    docs.append(Document(**doc_data))
                else:
                    raise ValueError("Documents must be serialized as dictionaries.")
                    
            item["documents"] = docs
            cases.append(ExperimentCase(**item))
            
        return cases
        
    @staticmethod
    def load_jsonl(file_path: str) -> List[ExperimentCase]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Benchmark file not found: {file_path}")
            
        cases = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                item = json.loads(line)
                
                docs = []
                for doc_data in item.get("documents", []):
                    if isinstance(doc_data, dict):
                        docs.append(Document(**doc_data))
                        
                item["documents"] = docs
                cases.append(ExperimentCase(**item))
                
        return cases
