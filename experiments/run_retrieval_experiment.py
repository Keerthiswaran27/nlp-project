import os
import sys
import time
import argparse
from tqdm import tqdm
from datetime import datetime

# Add src to python path for direct execution
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from conflictlens.config.config import ExperimentConfig
from conflictlens.data.benchmark import BenchmarkLoader
from conflictlens.retrieval.chunker import Chunker
from conflictlens.retrieval.embedder import Embedder
from conflictlens.retrieval.vector_store import VectorRetriever
from conflictlens.experiments.tracker import ExperimentTracker
from conflictlens.schemas import ExperimentRun, RetrievalResult

def run_experiment(config_path: str = None, dataset_path: str = None):
    # 1. Load Configuration
    if config_path and os.path.exists(config_path):
        config = ExperimentConfig.from_yaml(config_path)
    else:
        print("Using default configuration.")
        config = ExperimentConfig.default()
        
    print(f"Configuration loaded: {config.to_dict()}")

    # 2. Setup Components
    chunk_size = config.get("retrieval.chunk_size", 500)
    chunk_overlap = config.get("retrieval.chunk_overlap", 50)
    embedder_model = config.get("retrieval.embedder_model", "all-MiniLM-L6-v2")
    top_k = config.get("retrieval.top_k", 5)
    
    chunker = Chunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    embedder = Embedder(model_name=embedder_model)
    
    # We use an ephemeral Chroma instance per experiment run to avoid cross-contamination
    retriever = VectorRetriever(embedder=embedder, persist_directory=None)
    tracker = ExperimentTracker(results_dir=os.path.join("results"))

    # 3. Load Cases
    if not dataset_path or not os.path.exists(dataset_path):
        print(f"Dataset not found: {dataset_path}. Please provide a valid JSON benchmark file.")
        return
        
    print(f"Loading dataset from {dataset_path}...")
    cases = BenchmarkLoader.load_json(dataset_path)
    print(f"Loaded {len(cases)} cases.")

    # 4. Run Retrieval Pipeline
    results = []
    
    run_info = ExperimentRun(
        experiment_id=config.get("experiment.id", "retrieval_baseline"),
        timestamp=datetime.now().isoformat(),
        configuration=config.to_dict(),
        model_info=embedder.get_info(),
        dataset_version=os.path.basename(dataset_path)
    )

    print("Running retrieval pipeline...")
    for case in tqdm(cases, desc="Processing cases"):
        start_time = time.time()
        
        # A. Chunk all documents for this case
        all_case_chunks = []
        for doc in case.documents:
            chunks = chunker.chunk_document(doc)
            all_case_chunks.extend(chunks)
            
        # B. Index into ephemeral collection for the current case
        # To avoid cross-case leakage, we create a fresh retriever/collection per case,
        # or just clear the collection. For simplicity, we just use a fresh ephemeral one per case.
        case_retriever = VectorRetriever(embedder=embedder, persist_directory=None, collection_name=f"case_{case.case_id.replace('-', '_')}")
        case_retriever.add_chunks(all_case_chunks)
        
        # C. Retrieve
        retrieved_chunks = case_retriever.retrieve(query=case.query, top_k=top_k)
        
        latency = (time.time() - start_time) * 1000
        
        # D. Record
        results.append(RetrievalResult(
            case_id=case.case_id,
            query=case.query,
            retrieved_chunks=retrieved_chunks,
            latency_ms=latency
        ))

    # 5. Save Results
    saved_path = tracker.save_retrieval_results(run_info, results)
    print(f"Experiment complete. Results saved to: {saved_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run ConflictLens Retrieval Baseline")
    parser.add_argument("--config", type=str, help="Path to config YAML file", default=None)
    parser.add_argument("--dataset", type=str, help="Path to benchmark JSON file", required=True)
    args = parser.parse_args()
    
    run_experiment(config_path=args.config, dataset_path=args.dataset)
