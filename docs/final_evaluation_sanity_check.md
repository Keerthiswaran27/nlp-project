# Final Evaluation Sanity Check

**Date:** 2026-08-26  
**Status:** SANITY CHECK COMPLETE

This document provides a final, rigorous methodological review of the proposed three-track evaluation redesign for ConflictLens (Track 1: Controlled, Track 2: Real-World Pilot, Track 3: Metamorphic), validating its scientific defensibility prior to implementation.

---

## 1. DOES TRACK 1 ACTUALLY TEST CONFLICTLENS?

**Yes, but with one specific limitation regarding Phase 1 (Retrieval).**

Track 1 perfectly tests:
- **Phase 2:** Extraction, Normalization, Detection, Classification, Severity, Trust.
- **Phase 3:** Adaptive Policy selection and conflict-aware Generation.

**The Limitation:** Track 1 operates on pre-constructed evidence chunks. It does *not* evaluate Phase 1's initial retrieval capability over a massive, messy corpus. 
*Sanity Check Verdict:* This is methodologically acceptable. The core research question is how RAG behaves *when retrieved evidence conflicts*, not whether traditional dense retrieval can find documents. Testing Phase 2/3 on controlled inputs isolates the framework's novel contributions perfectly.

---

## 2. SYNTHETIC-DATA VALIDITY

**Risk:** Synthetic cases degrade into trivial lexical matching (e.g., "The number is 10" vs "The number is 20"), rewarding brittle keyword-matching rather than deep reasoning.

**Mitigation Requirement:** Track 1 construction must enforce high linguistic diversity. Cases must vary in:
- **Wording / Syntax:** Active vs. passive voice, differing vocabulary (e.g., "increased by 20%" vs "saw a one-fifth reduction").
- **Evidence Length:** Conflicts buried inside multi-sentence chunks containing irrelevant distractor information.
- **Partial Overlap:** Sources that agree on Entity A but conflict on Entity B.
- **Corroborating Noise:** Adding a third chunk that weakly supports one side to test whether the system handles multi-source trust aggregation.

*Sanity Check Verdict:* If constructed manually by a researcher with these variations, Track 1 will vigorously test the reasoning engine. Automated programmatic generation (LLM-based) should be strictly avoided for case creation unless heavily manually curated.

---

## 3. GROUND TRUTH VALIDITY

For Track 1, ground truth is defined *by design*. Can we know the labels deterministically?

- **Conflict Exists?** YES (Deterministic).
- **Conflict Type?** YES (Deterministic).
- **Severity?** PARTIAL. We control the *magnitude* of the conflict (e.g., 2% difference vs. 50% difference), which establishes ordinal ground truth (Low vs. High). We do not know the exact [0,1] score the system should output.
- **Expected Policy?** YES (Deterministic). If we construct a High severity conflict between two equally trusted sources, the expected policy is strictly `PRESENT_CONFLICT`.
- **Expected Answer Constraints?** YES (Deterministic). If policy is `ABSTAIN`, the answer must contain refusal language.

*Sanity Check Verdict:* The ground truth definitions are solid, provided the case builder strictly records the intended labels *before* running the system.

---

## 4. METRICS

- **Precision/Recall/F1:** Correct for binary detection and multi-class classification.
- **Macro-F1:** Crucial for preventing the `SEMANTIC` class from dominating the `AUTHORITY` or `VERSION` classes.
- **Severity:** Evaluated via Spearman rank correlation against injected magnitude. Correct.
- **Policy Selection:** Evaluated via categorical accuracy and F1. Correct.
- **Final Answer Quality:** Evaluated by LLM-as-Judge on faithfulness and conflict acknowledgment. Correct.

*Sanity Check Verdict:* The metrics align with the research claims. No replacement of F1 is needed, and the separation of policy metrics from generation metrics is mathematically sound.

---

## 5. BASELINE FAIRNESS

**The Fairness Problem:** System A (Standard RAG) and System D (Full ConflictLens) start with identical queries and initial chunks. However, System D's policy might trigger `ADDITIONAL_RETRIEVAL`. If System D receives more chunks, comparing A and D conflates the benefit of *conflict awareness* with the benefit of *just reading more text*.

**The Solution:** 
The fairest apples-to-apples baseline comparison is **System A vs. System C** (ConflictLens with Adaptive Policy, but NO Additional Retrieval; forced to ABSTAIN if trust is too low). 
- System A and System C see the exact same bytes of evidence.
- If System C produces a more faithful, appropriately uncertain answer, the improvement is 100% attributable to the Conflict Intelligence Engine and Policy.
- System D vs. System A is a system-level budget comparison, testing the full framework's value. Both must be reported, but C vs. A proves the core algorithmic claim.

*Sanity Check Verdict:* Baseline fairness is guaranteed if C vs. A is highlighted as the strict controlled comparison.

---

## 6. MOST IMPORTANT EXPERIMENT

**The Central Claim:** "ConflictLens improves RAG behavior when retrieved evidence conflicts."

**The Experiment:** 
- **Input:** Track 1 Test set, specifically the CONFLICT subset (identically provided to both systems).
- **Systems:** System A (Standard RAG) vs. System C (ConflictLens - No Additional Retrieval).
- **Expected Output:** System A will likely hallucinate a resolution or confidently cherry-pick one source. System C will output either `PRESENT_CONFLICT` or `ABSTAIN`.
- **Metrics:** `Conflict Acknowledgment Rate` (Binary 0/1, via Judge) and `Answer Faithfulness` (Ordinal 0-3, via Judge).
- **Statistical Test:** McNemar's test on Conflict Acknowledgment (paired binary outcomes). Wilcoxon signed-rank on Faithfulness.
- **Success Criterion:** System C shows a statistically significant increase in Conflict Acknowledgment (p < 0.05) and no degradation in Faithfulness.

---

## 7. ABLATION

The repository (`orchestrator_v2.py`) already implements exactly the correct ablation paths. No new components need to be invented:

- **System A:** Standard RAG.
- **System B:** ConflictLens (No Policy) — Runs detection, forces `NORMAL_ANSWER`.
- **System C:** ConflictLens (No Additional Retrieval) — Runs detection and policy, converts AR to `ABSTAIN`.
- **System D:** Full ConflictLens — Runs everything.

*Sanity Check Verdict:* The ablation set is minimal, useful, and exactly maps to existing architecture.

---

## 8. METAMORPHIC TESTS (TRACK 3)

Invariants to test (N≈50):
1. **Order Invariance:** Swap Chunk 1 and Chunk 2 -> Expected: Conflict edges, severity, and policy decision remain exactly identical.
2. **Noise Invariance:** Append an irrelevant chunk (e.g., a recipe) -> Expected: Original conflict edges remain detected; policy remains unchanged.
3. **Paraphrase Invariance:** Rewrite Evidence A using synonyms -> Expected: `SEMANTIC` conflict edge persists above threshold.
4. **Resolution Injection:** Replace Evidence B with text matching Evidence A -> Expected: Policy strictly shifts from `PRESENT_CONFLICT` to `NORMAL_ANSWER`.
5. **Magnitude Monotonicity:** In a `NUMERICAL` conflict, change Evidence B from a 10% diff to a 50% diff -> Expected: Severity score strictly increases or remains at 1.0 ceiling.

*Sanity Check Verdict:* These tests have deterministic expected outcomes. Any failure indicates a bug in normalization, blocking, or policy logic.

---

## 9. REAL-WORLD PILOT (TRACK 2)

**How to describe the 30 AVeriTeC cases:**
- "A small-scale, researcher-reviewed real-world pilot."
- "An ecological validity check on naturally occurring evidence."

**How NOT to describe them:**
- ❌ "Gold standard"
- ❌ "Statistically representative"
- ❌ "Independently human-validated"
- ❌ "Ground truth"

*Sanity Check Verdict:* Acknowledging the single-annotator/researcher-reviewed nature of this track protects the paper's integrity. It serves strictly to prove the framework doesn't crash on messy web text.

---

## 10. SAMPLE SIZE

**Is N=150 (Track 1) justified?**
- We have 6 classes (NO_CONFLICT, NUMERICAL, TEMPORAL, VERSION, AUTHORITY, SEMANTIC).
- N=150 total means 25 cases per class.
- Split: 5 Dev (for threshold calibration), 20 Test (for evaluation).
- 20 Test cases per class is the minimum practical number to generate a meaningful per-class F1 score (a single failure is a 5% drop, providing decent granularity). 
- Total CONFLICT Test cases = 100. This provides >80% statistical power for McNemar's test assuming a moderate effect size (e.g., System A acknowledges conflicts 10% of the time, System C 60% of the time).
- 150 cases takes a researcher ~5-8 hours to write manually, which is highly practical.

*Sanity Check Verdict:* 150 is the "Goldilocks" number. 50 would lack statistical power; 500 would be exhausting to hand-author with high quality.

---

## 11. PAPER CLAIMS MAPPING

| Claim | Experiment | Metric | Dataset/Track | Strength of Evidence | Limitation |
|:---|:---|:---|:---|:---|:---|
| 1. Reliable detection | Phase 2 vs Ground Truth | F1, Precision, Recall | Track 1 (Test) | Strong (Statistical) | Limited to controlled syntax |
| 2. Accurate classification | Phase 2 vs Ground Truth | Macro-F1, Confusion Matrix | Track 1 (Test) | Strong (Statistical) | Requires explicit conflict markers |
| 3. Appropriate Policy | System C vs Ground Truth | Categorical Acc, F1 | Track 1 (Test) | Strong (Statistical) | Depends on calibrated dev thresholds |
| 4. Better RAG Answers | System C vs System A | Acknowledgment Rate, Wilcoxon | Track 1 (Test) | Strong (Statistical) | Relies on LLM-as-Judge rubric |
| 5. Policy Robustness | Track 3 Invariance Tests | Pass/Fail Rate | Track 3 | Absolute (Deterministic) | Does not test unseen adversarial attacks |
| 6. Ecological Validity | Systems A & D on AVeriTeC | Descriptive analysis | Track 2 | Weak (Exploratory) | Underpowered, single-annotator |

---

## 12. FINAL GO/NO-GO

**Verdict: GO WITH MODIFICATIONS**

The methodology is scientifically rigorous and safely navigates the constraints of the project.

**Required Modifications Before Implementation:**
1. **System C vs. System A emphasis:** The experimental design must explicitly position System C (not System D) as the primary fair baseline comparison against System A for measuring conflict-awareness, to prevent the "more tokens retrieved" confounder.
2. **Linguistic Diversity Enforcement:** The Track 1 case generation tool/script must explicitly prompt the researcher to vary phrasing and include noise chunks, preventing trivial lexical cases.
3. **Track 1 Additional Retrieval Mocking:** For System D to function in Track 1, the benchmark structure must include pre-written `mock_additional_chunks` that the orchestrator can draw from when `ADDITIONAL_RETRIEVAL` is triggered.

Implementation of the benchmark construction tools may now begin.
