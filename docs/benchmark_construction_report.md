# ConflictLens Benchmark Construction Report

**Status**: HUMAN ANNOTATION PENDING / BENCHMARK NOT SEALED

This report documents the current state of the ConflictLens benchmark construction process. In strict adherence to research integrity rules, no cases, provenances, or human annotations have been fabricated. Because external data acquisition and human annotation are unavailable in the current automated environment, this report serves to define the manual population pipeline and report current readiness.

---

## Part 1: Sourcing Strategy & Data Pipeline

### 1. Suitable Candidate Datasets/Sources
To construct a defensible `REAL` benchmark, the following sources are identified for manual collection:
*   **Wikipedia Edit Histories (e.g., WiCE, WikiRevQA)**: Rich in naturally occurring edits and disagreements.
*   **Fact-Checking Datasets (e.g., FEVER, Multivers)**: Useful for finding explicit contradiction pairs.
*   **Multi-hop QA Datasets (e.g., HotpotQA, 2WikiMultihopQA)**: Useful bases for constructing `CONTROLLED` cases where natural conflicts are too sparse.
*   **Financial & News Reports**: For `NUMERICAL` and `AUTHORITY` conflicts (e.g., casualty reports, quarterly earnings revisions).

### 2. Conflict Types Realistically Provided by Sources
*   **NO_CONFLICT**: Easily sourced from any standard QA dataset (e.g., SQuAD, Natural Questions).
*   **NUMERICAL**: Financial reports, polling data, or historical dimension disagreements.
*   **TEMPORAL**: Wikipedia edit histories (e.g., "CEO of X in 2020" vs "CEO of X in 2022").
*   **VERSION**: Technical documentation or software changelogs.
*   **AUTHORITY**: News articles or political statements from opposing entities.
*   **SEMANTIC**: Difficult to source organically in isolation; may require `CONTROLLED` generation using base facts from HotpotQA mutated for logical contradiction.

### 3. Automatically Importable Fields
When importing from standard datasets, the following fields can be populated programmatically:
*   `case_id` (Derived from source UUID)
*   `query` (Source question)
*   `domain` (Source category)
*   `source_documents` & `retrieved_chunks` (Original texts mapped to chunks)
*   `source_provenance` (Dataset name, URL, exact base context)
*   *If the source dataset provides a label (e.g., FEVER "REFUTES"), it must be imported as `SOURCE_LABEL` in the metadata, NOT as the human ground truth.*

### 4. Fields Requiring Independent Human Annotation
Two independent annotators (plus an adjudicator) must manually label the following without seeing ConflictLens predictions:
*   `conflict_exists` (Boolean)
*   `conflict_type` (Taxonomy Enum)
*   `severity` (Float 0.0 - 1.0)
*   `evidence_correctness` (Chunk ID or Null)
*   `expected_policy_action` (NORMAL_ANSWER, ADDITIONAL_RETRIEVAL, PRESENT_CONFLICT, ABSTAIN_OR_UNCERTAIN)

### 5. What Remains to be Collected Manually
*   Manual execution of the data extraction scripts to pull ~375 raw candidate text pairs.
*   Human annotation of all candidate pairs using the `annotation_template.json` format.
*   Resolution of inter-annotator disagreements.
*   Final compilation into `dev.jsonl` (75) and `test.jsonl` (300).

---

## Part 2: Current Benchmark Status

The following metrics reflect the actual, un-fabricated state of the `benchmark_v1` dataset:

| Metric | Status / Count |
| :--- | :--- |
| **6. Current actual defensible case count** | 0 (Awaiting human sourcing) |
| **7. REAL count** | 0 |
| **8. CONTROLLED count** | 0 |
| **9. Count per conflict type** | 0 across all types |
| **10. Current Dev/Test status** | Unpopulated (`dev_unannotated.jsonl` and `test_unannotated.jsonl` are scaffolded) |
| **11. Validation status** | Infrastructure ready (`experiments/validate_benchmark.py`). Passes on 6-case pilot. |
| **12. Power-analysis status** | Infrastructure ready (`experiments/power_analysis.py`). N=300 yields >0.99 power for expected medium effect size. |
| **13. Annotation status** | **PENDING** (Templates and schemas are prepared; humans required). |
| **14. Ready to freeze?** | **NO**. The benchmark is explicitly NOT SEALED. |

> [!WARNING]  
> The 6-case pilot (`data/benchmark/pilot/`) exists solely for validating the JSON schema and leakage scripts. It is explicitly tagged as an engineering pilot and is NOT part of the final `benchmark_v1`.

**Final Action**: The repository is securely paused. No experiments have been executed on the test set, and no data has been fabricated. Proceed with external manual data acquisition.
