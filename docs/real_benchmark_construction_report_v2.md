# Phase 4A Real-World Benchmark Construction Report v2

**Generated:** 2026-08-25  
**Status:** BENCHMARK NOT SEALED — HUMAN VALIDATION QUEUED  
**Analyst:** Deterministic Evidence Pipeline

---

## 1. Starting Candidate Count
- **Initial Mined:** 1,000 candidates
- **FEVEROUS:** 500 (Excluded previously due to unrecoverable SQLite dependency)
- **AVeriTeC (Input to this phase):** 350 candidates

## 2. Screening Methodology
An automated, deterministic Python pipeline (`experiments/build_real_benchmark.py`) was applied to the 350 candidates. AI predicted labels were strictly **quarantined**. Candidates were screened based purely on evidence text:
- **Length filter:** Excluded cases where Evidence A or B was < 8 words.
- **Single-word filter:** Excluded cases where Evidence B was a single-word answer (e.g., "Yes", "No", "14.0").
- **Duplicate filter:** Excluded cases where Jaccard token overlap between Evidence A and B > 0.85 (indicates copy-paste from the same source).
- **Quality Tiers:** Candidates were placed into Tier 1 (Strong explicit conflict signal + independent sources), Tier 2 (Moderate), Tier 3 (Weak but sufficient length), or EXCLUDE.

## 3. Provenance Verification Methodology
Provenance was verified by checking the `source_urls_or_document_ids` field. The pipeline parsed URLs to determine if Evidence A and Evidence B originated from independent domains. 
- *Observation:* A deep spot-check of Tier 1 cases revealed that while URLs are distinct, AVeriTeC fact-checkers often assemble evidence discussing *different aspects* of a claim. Thus, distinct URLs do NOT automatically mean a genuine conflict. Human review remains mandatory to verify entity/attribute alignment.

## 4. Number Automatically Rejected
**139 candidates** were automatically rejected (Tier EXCLUDE):
- 106: Clearly insufficient evidence length
- 31: Clear single-word answers (unrecoverable context)
- 2: Clear duplicate evidence

## 5. Number Requiring Human Review
**211 candidates** have sufficient evidence length to be reviewed. However, to minimize human workload, the queue is prioritized:
- **Tier 1 (Priority):** 29 cases (Strongest deterministic signals: numerical, temporal, semantic, or multi-source controls)
- **Tier 2:** 89 cases (Moderate evidence)
- **Tier 3:** 93 cases (Weak evidence)

**Action taken:** A minimized `real_human_review_queue.jsonl` containing **118 cases** (Tier 1 + Tier 2) was generated. Tier 3 was excluded to reduce workload.

## 6. Number of Defensible REAL Candidates
**Currently 0.** No cases are labeled `REAL` yet. The source dataset label (e.g., *Refuted*, *Conflicting Evidence*) is a claim-level verdict, not proof of inter-document conflict. All 118 queued cases are strictly `NEEDS_HUMAN_REVIEW`.

## 7. REAL / NO_CONFLICT Distribution
Pending human review. The pipeline deterministically identified **4 strong NO_CONFLICT controls** (cases where two independent sources agree on the same fact), but these still require human sign-off.

## 8. Conflict-Type Distribution
Pending human review. Based on deterministic text signals (not AI ground truth), the queue contains:
- 49 Numerical conflict candidates
- 9 Semantic conflict candidates
- 1 Temporal conflict candidate
- 4 NO_CONFLICT controls
- 55 Uncategorized cases requiring human reading

## 9. Domain Distribution
Mixed (Politics, Health, Economics, etc.). Final distribution will be calculated post-adjudication.

## 10. Evidence-Quality Distribution
- Tier 1: 29 cases
- Tier 2: 89 cases
- Tier 3: 93 cases (Excluded from queue)

## 11. Human-Review Workload
The workload has been drastically reduced from 350 ambiguous cases to a highly targeted set:
- **Minimal Pilot:** Reviewing only the **29 Tier 1 cases** takes ~30-45 minutes and will yield an estimated 10-15 genuine REAL cases.
- **Full Queue:** Reviewing all **118 Tier 1+2 cases** takes ~2-3 hours and will yield an estimated 40-60 genuine REAL cases.

## 12. AI Annotation Role
Quarantined. `ai_full_annotations.jsonl` was used only to extract the AI's predicted conflict type as a background signal. AI labels are explicitly **omitted** from the `real_human_review_queue.jsonl` to prevent anchoring bias during human annotation.

## 13. Power Analysis
- **Available N:** If the 29 Tier 1 cases are reviewed, expect ~10-15 Test cases. If the 118 queue is reviewed, expect ~40-60 Test cases.
- **Required N (McNemar's test, α=0.05, Power=0.80, OR=2.0):** ~75-100 Test cases.
- **Conclusion:** Any benchmark constructed from this localized AVeriTeC subset will be **UNDERPOWERED** for definitive statistical claims (p-values will be wide). It is scientifically defensible ONLY as an **Engineering Pilot Benchmark** to validate pipeline behavior and policy execution. The paper must explicitly disclose this power limitation.

## 14. Leakage Validation
Dev/Test splits have not been created yet (`case_count=0` in manifest). Leakage validation script (`validate_benchmark.py`) will be executed immediately after the benchmark is sealed.

## 15. Schema Validation
The `real_human_review_queue.jsonl` successfully aligns with the project's annotation schema.

## 16. Current Benchmark Status
**NOT SEALED.**

## 17. Exact Next Step
The user must decide the human review strategy:
1. **Option A (Minimal Pilot):** Manually review only the 29 Tier-1 cases in `real_human_review_queue.jsonl` to establish a 10-15 case engineering pilot.
2. **Option B (Extended Pilot):** Manually review the full 118-case queue.

Once the strategy is chosen, the annotator must open the queue, read Evidence A and Evidence B, and confirm whether they genuinely contradict regarding the exact same entity/attribute.
