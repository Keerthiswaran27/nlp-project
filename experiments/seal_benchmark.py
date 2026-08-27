import json
import os
import hashlib
from datetime import datetime

def seal_benchmark():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    manifest_path = os.path.join(base_dir, "manifest.json")
    sealed_manifest_path = os.path.join(base_dir, "manifest_sealed.json")
    
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
        
    # Read files to compute hashes
    dev_path = os.path.join(base_dir, "track1_dev.jsonl")
    test_path = os.path.join(base_dir, "track1_test.jsonl")
    meta_path = os.path.join(base_dir, "track3_metamorphic.jsonl")
    
    def hash_file(path):
        if not os.path.exists(path): return None
        with open(path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
            
    manifest['dev']['file_hash'] = hash_file(dev_path)
    manifest['test']['file_hash'] = hash_file(test_path)
    manifest['metamorphic'] = {
        'total_cases': 294,
        'file_hash': hash_file(meta_path)
    }
    
    manifest['dev']['sealed'] = True
    manifest['test']['sealed'] = True
    manifest['sealed_timestamp'] = datetime.utcnow().isoformat()
    manifest['benchmark_status'] = "IMMUTABLE_SEALED"
    
    with open(sealed_manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
        
    print(f"Benchmark sealed at {sealed_manifest_path}")

if __name__ == "__main__":
    seal_benchmark()
