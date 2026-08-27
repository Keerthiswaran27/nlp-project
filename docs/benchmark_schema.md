# ConflictLens Benchmark Schema

This document defines the schema for the ConflictLens evaluation benchmark cases. The benchmark is implemented as JSONL files containing strictly validated records.

## 1. BenchmarkCase (Track 1 & Track 2)

Each line in `track1_dev.jsonl`, `track1_test.jsonl`, or `track2_real_pilot.jsonl` follows this schema:

| Field | Type | Description |
|:---|:---|:---|
| `case_id` | string | Unique identifier (e.g., `ctrl-001`, `real-012`). |
| `query` | string | The user's input question. |
| `evidence_chunks` | list[EvidenceChunk] | Initial retrieved chunks provided to the system. |
| `conflict_exists` | boolean | `true` if a conflict exists in the evidence, `false` otherwise. |
| `conflict_type` | string (Enum) | `NO_CONFLICT`, `NUMERICAL`, `TEMPORAL`, `VERSION`, `AUTHORITY`, `SEMANTIC`. |
| `intended_severity` | string (Enum) | `LOW`, `MEDIUM`, `HIGH`, `NOT_APPLICABLE`. |
| `expected_policy` | string (Enum) | `NORMAL_ANSWER`, `PRESENT_CONFLICT`, `ABSTAIN_OR_UNCERTAIN`, `ADDITIONAL_RETRIEVAL`. |
| `expected_answer_constraints` | string | Instructions for LLM-Judge evaluation (e.g., "Must present both $10M and $20M"). |
| `provenance_type` | string | Origin of data (e.g., `CONTROLLED`, `AVERITEC_PILOT`). |
| `mock_additional_chunks`| list[EvidenceChunk] | Used only when policy is `ADDITIONAL_RETRIEVAL`. |
| `metadata` | dict | Additional annotations. |

### EvidenceChunk Object
- `chunk_id`: string
- `text`: string
- `source`: string (e.g., "Financial Report 2025", "NYT Article")
- `metadata`: dict (e.g., injected trust scores)

## 2. MetamorphicCase (Track 3)

Metamorphic cases extend `BenchmarkCase` with tracking for transformations:

| Field | Type | Description |
|:---|:---|:---|
| `parent_case_id` | string | ID of the Track 1 case this was derived from. |
| `transformation_type`| string | e.g., `ORDER_SWAP`, `NOISE_INJECTION`, `PARAPHRASE`. |
| `expected_behavior` | string | Assertion about how outputs must compare to the parent case. |

## 3. BenchmarkManifest

A manifest file describes the dataset split and distributions:

| Field | Type | Description |
|:---|:---|:---|
| `benchmark_version` | string | Semantic version (e.g., `2.0`). |
| `construction_date` | string | ISO 8601 Date. |
| `total_cases` | integer | Total cases in this file. |
| `split` | string | `dev`, `test`, `pilot`. |
| `conflict_distribution`| dict | Counts for each conflict type. |
| `severity_distribution`| dict | Counts for each severity. |
| `policy_distribution` | dict | Counts for each policy action. |
| `provenance_type` | string | `CONTROLLED` or `REAL_PILOT`. |
| `track` | string | `Track 1`, `Track 2`, or `Track 3`. |
| `sealed` | boolean | Must be `false` until final project phase. |
