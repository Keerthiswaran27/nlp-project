# Phase 1: Experimental RAG Foundation & Benchmark Infrastructure

This document describes the Phase 1 implementation of the ConflictLens research prototype.

## Objective
Phase 1 establishes the baseline infrastructure necessary to load benchmark cases, chunk documents with provenance, retrieve evidence using local embeddings, and store reproducible experimental results. It strictly avoids production overhead and does not yet include ConflictLens-specific detection logic.

## Architecture Implemented

*   **Schemas (`src/conflictlens/schemas/`)**: Defines strict Pydantic models (`Document`, `Chunk`, `RetrievedChunk`, `ExperimentCase`, `RetrievalResult`, `ExperimentRun`, `ResultRecord`) to ensure data contracts between components.
*   **Document Loader (`src/conflictlens/retrieval/loader.py`)**: Supports PDF and TXT loading. Preserves page-level metadata.
*   **Chunker (`src/conflictlens/retrieval/chunker.py`)**: Splits documents into chunks with overlap while explicitly tracking page numbers and document source.
*   **Embedder (`src/conflictlens/retrieval/embedder.py`)**: Wraps `sentence-transformers` for local, reproducible embedding generation. Default is `all-MiniLM-L6-v2`.
*   **Vector Store (`src/conflictlens/retrieval/vector_store.py`)**: Wraps ChromaDB. Uses an ephemeral in-memory client by default for sterile experiment runs, mapping chunks to embeddings and retrieving top-k chunks.
*   **Config Manager (`src/conflictlens/config/config.py`)**: Loads YAML configuration (chunk size, embedder model, top-k) to prevent hidden/hardcoded parameters.
*   **Experiment Tracker (`src/conflictlens/experiments/tracker.py`)**: Dumps the complete `ResultRecord` schema to JSON in `results/raw/` after an experiment run.
*   **Runner (`experiments/run_retrieval_experiment.py`)**: The main controller. It iterates over a benchmark JSON, indexes chunks per case ephemerally, performs retrieval, and logs latency and outputs.

## How to Run the Retrieval Experiment

1.  Activate your virtual environment and ensure dependencies are installed (`pip install -e .`).
2.  Run the experiment script using the engineering smoke-test dataset:
    ```bash
    python experiments/run_retrieval_experiment.py --config experiments/configs/default.yaml --dataset data/benchmark/dummy_pilot.json
    ```

> [!NOTE]
> The `dummy_pilot.json` is strictly an **engineering smoke-test dataset** used to verify schema validation and pipeline execution. It is **not** the research benchmark. The 30–50 case Research Pilot will be constructed in a later phase.

## Example Result Structure

Results are stored in `results/raw/` as JSON. The structure follows the `ResultRecord` schema:

```json
{
  "run_info": {
    "experiment_id": "phase1_pilot_test",
    "timestamp": "2026-08-25T11:47:00.000000",
    "configuration": { ... },
    "model_info": { "model_name": "all-MiniLM-L6-v2", "dimension": 384 },
    "dataset_version": "dummy_pilot.json"
  },
  "results": [
    {
      "case_id": "case-001",
      "query": "What is the capital of France?",
      "retrieved_chunks": [
        {
          "chunk_id": "doc1-c0",
          "document_id": "doc1",
          "text": "The capital of France is Paris.",
          "source": "wiki_1.txt",
          "retrieval_score": 1.234,
          "retrieval_rank": 1,
          "metadata": { "chunk_index": 0 }
        }
      ],
      "latency_ms": 45.2
    }
  ],
  "summary": {
    "total_cases": 2,
    "average_latency_ms": 50.1
  }
}
```

## Known Limitations (Phase 1)
*   **PDF parsing** relies on `PyPDF2` which may struggle with complex layouts or OCR.
*   **Ephemeral ChromaDB** is used per case in the runner. For very large cases, this might introduce indexing overhead, but it guarantees no cross-case leakage for experiments.
*   The **Embedder** model downloads weights locally on first run.

## Phase 2 Readiness Status
Phase 1 is complete. The system can successfully load the benchmark schema, execute retrieval, and yield `RetrievedChunk` items containing necessary text and provenance. 
Phase 2 (Fact Extraction, Conflict Intelligence Engine) can immediately hook into the `RetrievedChunk` outputs.
