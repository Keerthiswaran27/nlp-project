# ConflictLens Candidate Mining Report
**Status**: UNSEALED / HUMAN VERIFICATION PENDING

## A. Dataset Acquisition
*   **AVeriTeC access status**: **FAILED**. Access blocked: "Dataset 'averitec/averitec' doesn't exist on the Hub or cannot be accessed" (Likely requires authenticated HuggingFace token).
*   **FEVEROUS access status**: **FAILED**. Access blocked: "Dataset scripts are no longer supported, but found feverous.py" (HuggingFace has deprecated `trust_remote_code` for dataset loading scripts in `datasets==5.0.1`).
*   **Versions**: N/A
*   **Provenance**: Official HuggingFace endpoints attempted.

## B. Processing
*   **Records processed**: 0
*   **Filtering rules implemented**: Scripts are wired to map standard facts, require provenance, and default to `UNDETERMINED` for ambiguous conflict categories.
*   **Candidate generation method**: Programmatic dataset loading via HuggingFace `datasets` library using `experiments/mine_conflict_candidates.py`.

## C. Candidate Counts
*   **Total candidates**: 0
*   **AVeriTeC candidates**: 0
*   **FEVEROUS candidates**: 0
*   **Proposed NO_CONFLICT**: 0
*   **Proposed NUMERICAL**: 0
*   **Proposed TEMPORAL**: 0
*   **Proposed VERSION**: 0
*   **Proposed AUTHORITY**: 0
*   **Proposed SEMANTIC**: 0
*   **UNDETERMINED**: 0

## D. Provenance
*   **Percentage with source provenance**: 0% (No data acquired)
*   **URLs/document IDs availability**: N/A

## E. Human Verification
*   **Number ready for human review**: 0
*   **Number needing additional evidence**: 0
*   **Annotation status**: PENDING MANUAL ACQUISITION

## F. Limitations
*   **What the datasets actually provide**: Based on schema documentation, AVeriTeC and FEVEROUS provide claim-verification evidence (Supported/Refuted), which does NOT inherently guarantee a multi-source contradiction.
*   **What our mining heuristics infer**: Without semantic extraction, most text mismatches can only safely be marked as `UNDETERMINED`.
*   **What still requires human judgment**: A human researcher must execute the dataset downloads outside this constrained sandbox, manually inspect the `UNDETERMINED` pairs, and assign proper conflict labels according to the Phase 4 taxonomy.

## G. Sample Candidates
*None available. (No genuine data could be accessed to provide representative samples without fabricating data).*
