# Phase 2: Conflict Intelligence Engine

This document describes the Phase 2 implementation of the ConflictLens research prototype.

## Objective
Phase 2 implements the core algorithmic pipeline for detecting, characterizing, and analyzing conflicts within retrieved evidence. It consumes `RetrievedChunk` objects from Phase 1 and produces a highly structured `ConflictReport`.

## Architecture & Module Responsibilities

*   **`schemas/engine.py`**: Defines the data contracts for Phase 2, including `Fact`, `ConflictEdge`, `ConflictGroup`, `EvidenceRanking`, and `ConflictReport`. All outputs preserve provenance back to the source chunks.
*   **`engine/extraction.py` & `llm_provider.py`**: Implements structured fact extraction. 
    *   **Real LLM Extractor**: Utilizes the OpenAI API (`gpt-4o-mini` by default) to cleanly extract `(Entity, Attribute, Value)` tuples adhering to a strict JSON schema. It explicitly preserves the source wording and does not judge conflicts. 
    *   **Prompt Version**: `v1.0`
    *   **Caching**: Responses are cached locally to disk based on an MD5 hash of the prompt configuration and chunk text to prevent duplicate identical inferences.
*   **`engine/normalization.py`**: Deterministically normalizes extracted facts (e.g., standardizing numeric strings like "75 percent" to "75.0%") to enable robust deterministic comparison.
*   **`engine/blocking.py`**: Generates canonical blocks based on `(Entity, Attribute)` keys. This drastically reduces candidate comparisons from $O(n^2)$ down to $O(b^2)$ within blocks.
*   **`engine/detectors.py`**: Contains specialized detectors mapping to the taxonomy:
    *   `NumericalDetector`: Uses explicit float casting and configurable relative tolerances. The numeric output represents a `detection_score` (margin of relative difference bounded to 1.0), NOT an absolute empirical probability.
    *   `TemporalDetector` & `VersionDetector`: Flags differing times/versions as `EXPLAINED_BY` (and `NO_CONFLICT`) rather than outright contradictions.
    *   `AuthorityDetector`: Flags contradictions if sources possess explicitly differing authority metadata. If metadata is missing for either fact, it explicitly returns an `UNKNOWN` edge to prevent fabricating authority.
    *   `SemanticDetector`: Uses `cross-encoder/nli-deberta-v3-small` to output calibrated probabilities of Contradiction/Entailment.
*   **`engine/graph.py`**: Implements the `ConflictGraph` and a `DeterministicCorrelationClustering` algorithm that greedily groups conflicts using a pivot strategy, explicitly avoiding the assumption that contradiction is transitive.
*   **`engine/analysis.py`**:
    *   **`SeverityEstimator`**: A fixed linear combination of disagreement magnitude (from `detection_score`) and conflicting sources, passed through a sigmoid function. *Note: This 0–1 value is a heuristic model estimate until it can be evaluated against annotated empirical cases.*
    *   **`TrustEstimator`**: Uses Logistic Regression coefficients to output $P(\text{correct} | \text{features})$, factoring in retrieval score, source rank, corroboration, and contradiction density. *Note: Currently uncalibrated. Output represents conditional probability given assumed features, NOT ground truth. The model parameters are kept isolated from held-out evaluation.*
    *   **`EvidenceRanker`**: Ranks facts primarily by estimated Trust.
*   **`engine/report_generator.py`**: Orchestrates the above modules into a single `process()` method returning the final `ConflictReport`.

## Complexity Instrumentation
The orchestrator records:
- Total facts
- Total blocks created
- Max block size
- Candidate comparisons (sum of pairwise within blocks)
- Actual comparisons executed
- Latency (ms)

## Testing Strategy

*   **Unit Tests (`tests/test_phase2.py`)**: Use deterministic mocked `Fact` objects to isolate and verify normalization, blocking, non-transitive clustering, and numerical detection without incurring LLM or NLI inference costs. 
*   **Research Integration Tests (`experiments/run_research_validation.py`)**: A distinct executable script containing integration tests for:
    - End-to-end DeBERTa NLI integration (downloads model weights).
    - Scalability instrumentation sanity check (verifying Blocking reduces pairs).
    - Strict categorical verification fixtures for NO_CONFLICT, NUMERICAL, TEMPORAL, VERSION, and AUTHORITY (including `UNKNOWN` authority fallbacks).
    - To use the Real LLM provider, set `OPENAI_API_KEY` before running the pipeline.

## Terminology Corrections & Limitations (Phase 2)
- **Numerical Confidence Terminology**: The edge field representing the magnitude/strength of numerical and logical contradictions is strictly named `detection_score` instead of `confidence`. For numerical differences, this is a bounded margin, not an explicit probability.
- **Authority Limitations**: The pipeline returns `UNKNOWN` for authority conflict checks unless specific organizational metadata is strictly defined in the `Fact` schema.
- True NLI execution requires downloading model weights and is slow without a GPU.
