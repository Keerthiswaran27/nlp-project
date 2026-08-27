# Human Validation Plan

**STATUS**: Human Validation Queue Prepared
**Subset Size**: 50 Candidates

## Objective
Rather than manually annotating all 350 cases, the benchmark workflow utilizes an AI-annotated base validated against a highly rigorous human validation subset. This document defines the protocol for the human validation phase.

## Validation Stratification Strategy
The 50-case sample was strictly stratified to over-sample edge cases and ensure balanced coverage across the AI's predictions:
- 10 cases: AI Low Confidence / Uncertain
- 10 cases: High Severity conflicts
- 10 cases: Numerical / Temporal conflicts
- 10 cases: Semantic / Authority conflicts
- 10 cases: Predicted NO_CONFLICT

## Tooling & Blind Annotation
*   The human annotators will use `annotator_1_validation.jsonl` and `annotator_2_validation.jsonl`.
*   **CRITICAL REQUIREMENT**: The human reviewers will NOT be exposed to the AI predictions, AI reasoning, or the original source dataset labels.
*   They will rely solely on the query, Evidence A, Evidence B, and available provenance.
*   They will follow the updated `docs/benchmark_annotation_guidelines.md`.

## Agreement & Validation Calculation
1.  **Human Agreement**: After Annotator 1 and 2 finish, Cohen's Kappa will be calculated between them.
2.  **Adjudication**: Disagreements between Annotator 1 and 2 will be sent to the adjudicator.
3.  **AI Validation Rate**: The final adjudicated human labels for the subset will be compared against the `ai_full_annotations.jsonl` labels to calculate the AI Validation Error Rate.

## Benchmark Construction Rule
Only after human validation will the final benchmark be sealed. The benchmark will explicitly preserve the `annotation_source` (e.g., `AI_PRELIMINARY_REVIEW` vs `HUMAN_VALIDATED_ADJUDICATED`) for total transparency.
