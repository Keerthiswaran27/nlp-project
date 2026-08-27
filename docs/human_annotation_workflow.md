# ConflictLens Human Annotation Workflow

**STATUS**: HUMAN ANNOTATION PILOT PREPARED  
**BENCHMARK STATUS**: UNSEALED

This document formalizes the reproducible human annotation workflow for constructing the final ConflictLens benchmark. The candidate screening phase yielded a strict human review queue, ensuring annotators only spend time on defensible candidates with available provenance.

## 1. Annotation Schema
For every candidate in the queue, annotators will independently populate the following schema:
*   `candidate_id`: String identifier (e.g., AV_local_41)
*   `conflict_exists`: Enum (`YES`, `NO`, `UNCERTAIN`)
*   `conflict_type`: Enum (`NO_CONFLICT`, `NUMERICAL`, `TEMPORAL`, `VERSION`, `AUTHORITY`, `SEMANTIC`, `NOT_APPLICABLE`)
*   `severity`: Enum (`LOW`, `MEDIUM`, `HIGH`, `NOT_APPLICABLE`)
*   `expected_policy_action`: Enum (`NORMAL_ANSWER`, `PRESENT_CONFLICT`, `ADDITIONAL_RETRIEVAL`, `ABSTAIN_OR_UNCERTAIN`, `NOT_APPLICABLE`)
*   `source_A_correct`: Enum (`YES`, `NO`, `UNCERTAIN`, `NOT_APPLICABLE`)
*   `source_B_correct`: Enum (`YES`, `NO`, `UNCERTAIN`, `NOT_APPLICABLE`)
*   `provenance_verified`: Enum (`YES`, `NO`, `UNCERTAIN`)
*   `annotator_confidence`: Enum (`LOW`, `MEDIUM`, `HIGH`)
*   `annotator_notes`: Free text string.

## 2. Independent Annotation Process
To guarantee scientific integrity, the process relies on two independent annotators.
*   **Complete Isolation**: Annotator 1 uses `annotator_1.jsonl` and Annotator 2 uses `annotator_2.jsonl`.
*   **Tooling**: The command-line utility `experiments/annotate_candidates.py` is provided for offline, distraction-free annotation.
*   **Command**: `python experiments/annotate_candidates.py --annotator 1` (or `2`).
*   **No Pre-computation**: The tool displays the raw evidence texts and sources, but HIDES the dataset's original label (e.g., AVeriTeC "REFUTED") to prevent bias. System-generated severity and expected action are also strictly omitted.

## 3. Conflict Taxonomy
Annotators must categorize conflicts according to the strict ontology:
1.  **NUMERICAL**: Same event/fact, incompatible numbers.
2.  **TEMPORAL**: Same event/fact, incompatible timestamps or chronological ordering.
3.  **VERSION**: Discrepancies arising from document/software version evolution.
4.  **AUTHORITY**: Contradictory statements where source credibility is the explicit axis of disagreement.
5.  **SEMANTIC**: Standard factual or logical incompatibilities not covered above.
6.  **NO_CONFLICT**: Evidence supports the same claim or discusses orthogonal topics.

## 4. Severity Rules
*   **LOW**: Minor discrepancy (e.g., rounding differences like 99.9 vs 100).
*   **MEDIUM**: Material difference, but the broader semantic meaning remains somewhat similar.
*   **HIGH**: Fundamentally alters the answer or safety implications (e.g., "safe to eat" vs "poisonous", or "65 mph" vs "75 mph").
*   **NOT_APPLICABLE**: For `NO_CONFLICT` cases.

## 5. Expected Policy Action Rules
Annotators map the scenario to the Phase 3 RAG behavior policy:
1.  **NORMAL_ANSWER**: When there is `NO_CONFLICT` or the conflict is `LOW` severity and easily resolved.
2.  **PRESENT_CONFLICT**: `HIGH`/`MEDIUM` severity conflict where credible sources genuinely disagree.
3.  **ADDITIONAL_RETRIEVAL**: `HIGH`/`MEDIUM` severity conflict where evidence is insufficiently trusted and requires more context.
4.  **ABSTAIN_OR_UNCERTAIN**: Evidence remains completely insufficient/unreliable even if we had more context.

## 6. Pilot Procedure
Before scaling to 350 candidates, an annotation pilot is enforced.
1.  A stratified 20-candidate subset was sampled (`pilot_queue.jsonl`).
2.  Both annotators will review these exact 20 cases.
3.  We calculate inter-annotator agreement.
4.  If agreement is poor (e.g., Kappa < 0.6), the annotation guidelines will be refined before annotating the remaining 330 cases.

## 7. Agreement Calculation
The script `experiments/calculate_agreement.py` will compute:
*   Cohen's Kappa for `conflict_exists`, `conflict_type`, `expected_policy_action`, `source_A_correct`, and `source_B_correct`.
*   Mean Absolute Difference (ordinal agreement) for `severity` by mapping the categorical values to numeric floats (LOW=0.2, MEDIUM=0.5, HIGH=0.9).

## 8. Adjudication Procedure
1.  Any candidate where annotators disagree on `conflict_exists`, `conflict_type`, `expected_policy_action`, or `severity` triggers adjudication.
2.  A third annotator (the Adjudicator) reviews the disputed candidate.
3.  The Adjudicator records the final truth in `data/benchmark/benchmark_v1/annotations/adjudicated.jsonl`.
4.  The original annotations in `annotator_1.jsonl` and `annotator_2.jsonl` remain **frozen and unmodified** to preserve the scientific record.

## 9. Benchmark Sealing Procedure
Once the pilot is complete, scaled to the full 350 queue, and adjudicated:
1.  The final `dev.jsonl` and `test.jsonl` files will be compiled solely from the adjudicated/agreed labels.
2.  The metadata `manifest.json` will be formally signed off.
3.  The benchmark status will transition from `UNSEALED` to `FROZEN`.
4.  Only then can the final Phase 4B experiments (Systems A/B/C/D) commence.
