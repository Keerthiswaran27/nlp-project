# ConflictLens Benchmark Quality Report
**Status**: CANDIDATE / HUMAN ANNOTATION PENDING

This report documents the status of the first actual collection batch for the ConflictLens research benchmark. In strict compliance with the project's research rules, no `REAL` or `CONTROLLED` cases have been fabricated.

## Sourcing Limitations

Upon inspecting the local environment (`data/raw/` and other directories), **no genuine source data is currently accessible.** We do not have local copies of Wikipedia Edit Histories, FEVER, HotpotQA, or equivalent verified factual datasets with reliable provenance. Furthermore, automated web scraping without human verification risks violating the non-negotiable rule against fabricating provenance and ground-truth reliability.

Therefore, the first actual collection batch could not be automatically extracted.

## Current Candidate Batch Metrics

| Metric | Count / Status |
| :--- | :--- |
| **1. Candidate source datasets** | None accessed |
| **2. Source provenance** | Unavailable |
| **3. Total candidate count** | **0** |
| **4. REAL count** | 0 |
| **5. CONTROLLED count** | 0 |
| **6. Count per conflict type** | 0 (All categories: NUMERICAL, TEMPORAL, VERSION, NO_CONFLICT, AUTHORITY, SEMANTIC) |
| **7. Count per domain** | 0 |
| **8. Number accepted** | 0 |
| **9. Number rejected** | 0 |
| **10. Rejection reasons** | N/A |
| **11. Number requiring human verification** | 0 currently staged |
| **12. Number ready for annotation** | 0 |
| **13. Any category shortages** | All categories require manual external sourcing |
| **14. Any taxonomy ambiguities discovered** | None |
| **15. Any provenance problems** | None |
| **16. Ready for human annotation?** | **NO** (Waiting for manual data injection) |

## Remaining Manual Collection Task

The repository has been securely staged to receive candidates at:
`data/benchmark/benchmark_v1/candidates/`
and recorded in `data/benchmark/benchmark_v1/candidate_manifest.json`.

**To proceed, a human researcher must:**
1. Manually download or access defensible candidate datasets (e.g., FEVER, Wikipedia edit logs).
2. Filter for actual conflicts belonging to our 6-category taxonomy.
3. Map these pairs to our JSON schema, preserving origin details in `source_provenance` and original dataset labels as `SOURCE_LABEL` (not `HUMAN_GROUND_TRUTH`).
4. Place the raw candidates into `data/benchmark/benchmark_v1/candidates/`.

Until this manual acquisition step is performed, the benchmark remains **UNSEALED**. No Systems A/B/C/D have been run.
