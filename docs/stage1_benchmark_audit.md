# Stage 1 Benchmark Audit Report

**Date:** 2026-08-26  
**Status:** AUDIT COMPLETE — Awaiting Stage 2 Expansion Approval

This document reports the final audit of the Stage 1 Controlled Benchmark infrastructure before proceeding to Stage 2 expansion. The audit rigorously inspects Track 1, Track 2, Track 3, policies, ground truth validity, and fairness constraints.

---

## 1. Track 1 Audit
- **Current Track 1 Case Count:** 30 (6 Dev, 24 Test)
- **Conflict-Type Distribution:** 5 NO_CONFLICT, 5 NUMERICAL, 5 TEMPORAL, 5 VERSION, 5 AUTHORITY, 5 SEMANTIC.
- **Questionable Cases Flagged:**
  - `ctrl-sem-003` (Kepler-186f climate): Ambiguous between SEMANTIC and AUTHORITY. It contrasts two scientific models (frozen wasteland vs temperate). While it represents a semantic contradiction, it borders on an authority dispute between two research groups.
  - `ctrl-auth-005` (Kyiv vs Kiev spelling): Questionable. Variations in spelling are often normalized by embedding models before conflict detection even runs. This might result in a trivial `NO_CONFLICT` evaluation despite being labeled as an `AUTHORITY` dispute over spelling.
  - `ctrl-tmp-005` (Roman Empire fall): Borderline between TEMPORAL and VERSION/SEMANTIC, depending on whether the system interprets the "Western" vs "Eastern" distinction as two different entities.

**Conclusion:** The vast majority of cases are linguistically diverse and correctly formulated. The flagged cases prove the necessity of manual curation over raw programmatic generation.

## 2. Policy Audit
- **Policy Distribution in Seed:** 6 `NORMAL_ANSWER`, 22 `PRESENT_CONFLICT`, 2 `ADDITIONAL_RETRIEVAL`.
- **ABSTAIN_OR_UNCERTAIN:** Currently 0 cases. 
  - *Analysis:* The frozen Phase 3 policy engine only outputs `ABSTAIN_OR_UNCERTAIN` if `max_trust < tau_trust` AND `is_second_round == True`. In a single-pass System C evaluation, the engine strictly outputs `ADDITIONAL_RETRIEVAL` for low-trust conflicts. Therefore, `ABSTAIN_OR_UNCERTAIN` cannot be a ground-truth expected policy for a single-pass evaluation. This is documented and no artificial cases were invented to force it.

## 3. Track 3 Audit
- **Current Track 3 Case Count:** 60 cases.
- **Implemented Transformations:**
  1. `ORDER_SWAP`: (Parent: Track 1). Expected invariants: conflict existence, conflict type, severity, policy.
  2. `NOISE_INJECTION`: (Parent: Track 1). Expected invariants: conflict existence, conflict type, severity, policy.
  3. `CONFLICT_RESOLUTION`: (Parent: Track 1). Expected changes: conflict existence -> False, conflict type -> NO_CONFLICT, severity -> NOT_APPLICABLE, policy -> NORMAL_ANSWER.
- **Missing Transformations:**
  - `PARAPHRASE`: Omitted. Cannot be implemented programmatically and deterministically without an LLM or brittle regex, which risks accidentally altering factual ground truth. Must be done manually during Stage 2.
  - `MAGNITUDE_MODIFICATION`: Omitted. The current ConflictLens `SeverityModel` does not explicitly guarantee monotonic severity scaling for arbitrary string manipulations (it relies on underlying NLP similarity metrics which are non-linear).

## 4. Ground-Truth Audit
- **Validation:** 100% of Track 1 ground-truth labels (existence, type, severity, policy) are strictly defined by the Python construction specification (`build_controlled_benchmark.py`). No AI predictions, LLM generation, or AVeriTeC/FEVEROUS datasets were used to determine labels.

## 5. Dataset Separation Audit
- **Track 1:** Completely independent, controlled cases.
- **Track 2 (Real Pilot):** `data/benchmark/benchmark_v1/real_pilot_verified_candidates.jsonl` remains completely untouched.
- **Track 3:** Exclusively derived from Track 1 Test cases.
- **Validation:** No leakage detected.

## 6. Fairness Audit
- **Validation:** System A and System C are strictly guaranteed to receive the exact same initial chunks from Track 1. System D's additional evidence is rigidly constrained to the `mock_additional_chunks` array, guaranteeing no unmonitored external retrieval advantages.

## 7. Metric Audit
- **Validation:** `evaluation.py` and `statistical_tools.py` accurately implement Precision, Recall, Macro-F1, policy accuracy, Spearman correlation, Wilcoxon signed-rank, McNemar's test, and bootstrap CIs. No single metric is claimed to prove superiority by itself.

## 8. Real Pilot Audit
- **Validation:** Track 2 is strictly documented as descriptive and exploratory. It has not been reinterpreted as gold-standard ground truth.

## 9. Report Correction
- **Action Taken:** The terminology has been corrected. *The benchmark construction and validation infrastructure has been structurally validated; scientific validity remains to be established through benchmark review and subsequent experiments.*

## 10. Execution State Confirmations
- Phase 1/2/3 logic: **UNTOUCHED**
- Track 2 pilot cases: **UNTOUCHED**
- Phase 4B experiments: **NOT EXECUTED**
- System A/B/C/D evaluation: **NOT EXECUTED**
- Benchmark status: **UNSEALED**

---
**Audit Complete.** The infrastructure is strictly compliant with the methodological requirements. Awaiting approval to proceed to Stage 2 expansion (N≈150).
