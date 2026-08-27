# AI-Assisted REAL Benchmark Expansion Report

**Generated:** 2026-08-25  
**Objective:** Determine if the REAL ConflictLens benchmark can be safely expanded via an AI verification protocol, avoiding additional manual annotation.

---

## 1. Proposed Verifier
A deterministic NLP-heuristics verifier was implemented (`experiments/validate_ai_verifier.py`) to simulate a strict AI verification component. It inspects Evidence A and Evidence B to determine:
- **Evidence Sufficiency:** Rejects fragments < 10 words.
- **Source Independence:** Parses URLs to guarantee ≥ 2 distinct domains.
- **Same Entity / Topic:** Uses Jaccard token overlap (excluding stopwords).
- **Actual Contradiction:** Extracts numbers and years to find explicit disjoint sets (NUMERICAL/TEMPORAL) and uses moderate-overlap bounds to proxy SEMANTIC contradictions.

## 2. Independence from Existing AI Annotations
This verifier was built entirely independently from the Phase 3 LLM pipeline and the previous `ai_full_annotations.jsonl`. It does not ingest the existing AI predictions, dataset labels, or confidences, ensuring a completely blind evaluation against the human ground truth.

## 3. Validation Methodology
The verifier was run blindly on the 30 human-validated cases (`real_pilot_annotator_1.jsonl`). Its predictions (CONFLICT vs. NO_CONFLICT) were then compared against the human labels to compute Accuracy, Precision, Recall, and F1 Score.

---

## 4. Performance Against 30 Human Cases

**Confusion Matrix:**
- **True Positives (TP):** 4
- **False Positives (FP):** 9
- **True Negatives (TN):** 10
- **False Negatives (FN):** 7

**Metrics:**
- **Accuracy:** 47.0%
- **Precision:** 31.0%
- **Recall:** 36.0%
- **F1 Score:** 33.0%

---

## 5. Error Analysis
The verifier fundamentally failed to replicate human judgement. The primary failure modes observed:
1. **Semantic Blindness (FN):** Human annotators correctly identified SEMANTIC conflicts where wording was vastly different (low topic overlap). The AI verifier rejected these as "No topic overlap (different entities)".
2. **Over-sensitivity to Nuance (FP):** In NO_CONFLICT cases where independent sources corroborated a nuanced fact, the AI verifier flagged them as CONFLICT simply because they contained disjoint numbers (e.g., one source mentioning a secondary statistic) or fell into a "moderate overlap" bucket.
3. **Contextual Inability:** The AI verifier could not determine if two disjoint numbers were actually referring to the *same* attribute (e.g., one source discussing 2012 policy vs. 2017 policy, which a human can reconcile, but the AI flagged as an explicit contradiction).

---

## 6. Predefined Acceptance Rule
To be as conservative as possible, the acceptance rule for AI expansion was defined as:
> **`AI_VERIFIED_REAL`** ONLY IF:
> 1. Verifier predicts `CONFLICT_EXISTS = YES`
> 2. Verifier confidence = `HIGH` (meaning an explicit, hard numerical or temporal contradiction was found)
> 3. Evidence sufficiency and source independence checks pass.
> 
> *Otherwise:* `NEEDS_HUMAN_REVIEW`

---

## 7. Application to Remaining Candidate Queue
Applying this strict acceptance rule to the remaining **88 candidates** in the human review queue yielded:

- **AI_VERIFIED_REAL (Expansion eligible):** 12 candidates
- **REJECTED (Insufficient/Duplicate):** 13 candidates
- **NEEDS_HUMAN_REVIEW (Ambiguous/Low Confidence):** 63 candidates

---

## 8. Defensibility & Limitations
**Is AI-assisted expansion scientifically defensible here?** 
**NO.**

With a precision of only 31% and an F1 score of 33%, the AI verifier is little better than random guessing. Even under the strictest acceptance rule, injecting the 12 `AI_VERIFIED_REAL` cases into the benchmark would severely compromise its integrity, as up to 69% of them are statistically likely to be False Positives (NO_CONFLICT cases masquerading as CONFLICT). 

**Important Statistical Limitation:** 
N=30 is a very small validation set, which means the true performance of the verifier might be slightly better or worse. However, an F1 score of 0.33 on 30 cases provides overwhelming evidence that the current AI verification protocol is unsafe. Expansion without additional human annotation is **not defensible**.

---

## 9. Recommended Benchmark Construction Path

**OPTION A is the only methodologically defensible path.** 
The final evaluation must rely **exclusively on the 30-case human-validated pilot.** 

We must not use Option B (AI-assisted expansion) because the AI's error rate destroys the ground-truth guarantee required for a REAL benchmark. We must not use Option C (Candidate pool) because unverified candidates cannot be used for Phase 4 evaluation.

**Recommendation:**
Proceed with Phase 4B engineering experiments using **ONLY** the 30 human-validated cases. In the paper, we will transparently report that the REAL benchmark size is limited (N=30) due to strict evidence quality requirements and the failure of automated verification, explicitly acknowledging the resulting statistical power limitations.
