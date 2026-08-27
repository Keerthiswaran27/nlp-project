# Final Pre-Experiment Benchmark Audit

**Date:** 2026-08-26  
**Status:** READY_TO_SEAL

This document serves as the final pre-experiment audit of the expanded Track 1 (148 cases) and Track 3 (294 cases) benchmarks following the targeted `ADDITIONAL_RETRIEVAL` repair. The benchmark has been mathematically validated against the frozen Phase 3 policy engine and all integrity constraints.

---

## 1. DATASET CONTENT
- **Track 1:** Exactly 30 Dev and 118 Test cases. 
- **Uniqueness:** All case IDs are perfectly unique. 
- **Overlap:** Dev and Test are strictly disjoint. 
- **Coverage:** All 6 conflict types are represented in a balanced distribution.
- **Negative Controls:** NO_CONFLICT cases represent genuine, linguistically diverse semantic equivalences, not trivial duplicates.

## 2. GROUND TRUTH
- **Independence:** 100% of labels are defined by the deterministic Python construction specification.
- **Integrity:** Zero labels are copied from AVeriTeC, FEVEROUS, human annotators, or LLMs. No external dataset records exist in Track 1.

## 3. POLICY CONSISTENCY (100% VALIDATED)
- I independently recomputed the expected Phase 3 policy for all 148 cases using the mathematical rules in `src/conflictlens/engine/policy.py` (`tau_trust = 0.5`).
- The 3 previously blocked `ADDITIONAL_RETRIEVAL` cases (`num-003`, `tmp-003`, `auth-011`) were repaired. Both evidence chunks in these cases now possess trust scores $< 0.5$. This guarantees `max_trust_in_group < 0.5`, which correctly and mathematically triggers the Phase 3 `ADDITIONAL_RETRIEVAL` logic without relying on the fallback action.
- **Result:** Zero policy mismatches exist.

## 4. EVIDENCE QUALITY
- **Factual Integrity:** Evidence chunks properly discuss the identical underlying event/fact.
- **Subjectivity:** Eliminated. Conflicts are based on objective state contradictions.
- **Boundaries:** Temporal, Version, Semantic, and Authority boundaries are distinct and unambiguous.

## 5. LINGUISTIC DIVERSITY
- **Keyword Robustness:** Simple keyword matching is impossible. The dataset relies on deep semantic contradiction (e.g., "recovered" vs "died", "pseudonym" vs "real name").

## 6. METAMORPHIC TRACK
- **Track 3 Validity:** 294 deterministic cases. 
- `ORDER_SWAP` and `NOISE_INJECTION` preserve labels perfectly.
- `CONFLICT_RESOLUTION` explicitly sets conflict to `False` and policy to `NORMAL_ANSWER`.

## 7. SYSTEM FAIRNESS
- **Apples-to-Apples:** System A (RAG) and System C (ConflictLens Adaptive) are rigidly restricted to the exact same initial Track 1 `evidence_chunks`.
- **System D:** Additional retrieval is strictly walled off using the predefined `mock_additional_chunks`, ensuring zero unfair internet-caching leakage.

## 8. REAL-WORLD TRACK
- **Separation:** The existing 30-case AVeriTeC pilot remains completely isolated in Track 2. It has not been used as ground truth for Track 1.

## 9. STATISTICAL VALIDITY
The evaluation logic rigorously delineates:
- **(a) Benchmark-label accuracy:** Precision/Recall/F1 for binary detection, Macro-F1 for classification, and policy accuracy.
- **(b) Answer-quality evaluation:** Independent of detection metrics.
- **(c) Policy-behavior evaluation:** McNemar's test is appropriately assigned for paired A vs C outcome comparisons.

---

## 10. FINAL DECISION: READY_TO_SEAL

All blockers have been resolved. The benchmark is scientifically sound, strictly compliant with the methodological redesign, and mathematically consistent with the frozen Phase 1/2/3 codebase.

### Final Sealing Checklist:
- [x] Case counts verified (N=148 Track 1, N=294 Track 3)
- [x] Policy engine logic aligns with ground truth
- [x] No external dataset contamination
- [x] No AI predictions used as ground truth
- [x] Phase 1, 2, and 3 code remains untouched

**The benchmark is cleared to be sealed and Phase 4B experiments may now begin.**
