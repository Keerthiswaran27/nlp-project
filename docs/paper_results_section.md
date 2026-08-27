# Results and Limitations

We evaluated the ConflictLens framework (System D) against a standard retrieval-augmented generation baseline (System A) on a pristine Track 1 Test set comprising 118 real-world and synthetic cases. The evaluation utilized a localized `qwen2.5:7b` language model configured with a temperature of 0. System A and System D received identical initial evidence sets. 

Our evaluation methodology strictly isolates conflict detection performance—the framework’s ability to recognize contradictory evidence—from downstream policy performance—the system’s ability to successfully act upon the conflict by adopting the human-expected conversational policy.

## Threshold Calibration
Prior to Test evaluation, rule-based routing thresholds were optimized on a disjoint 30-case Dev split using a compound grid-search objective: maximizing Conflict Detection F1 while heavily penalizing incorrect policy actions (Detection F1 + 0.1 × Policy Accuracy). This process yielded fixed thresholds of `tau_severity = 0.00` and `tau_trust = 0.23`, which remained frozen throughout the final 118-case evaluation. These thresholds are not universally optimal, but rather the mathematically selected boundaries for maximizing detection sensitivity within this specific frozen architecture.

## Conflict Detection Performance

ConflictLens demonstrated a robust ability to detect contradictory evidence within the input chunks. By operating at maximum sensitivity (`tau_severity = 0.00`), the framework successfully caught the vast majority of conflicts across various contradiction types.

### Table 1: Conflict Detection Metrics (System D)
| Metric | Value |
|--------|-------|
| **True Positives (TP)** | 95 |
| **False Positives (FP)** | 17 |
| **False Negatives (FN)** | 3 |
| **True Negatives (TN)** | 3 |
| **Precision** | 0.848 |
| **Recall** | 0.969 |
| **F1 Score** | 0.905 |
| **Macro-F1 (Across 6 types)** | 0.820 |

Furthermore, we measured a Pearson correlation coefficient of **0.348** between the ground-truth presence of a conflict and the framework’s predicted severity score, indicating a positive but moderately noisy signal in continuous severity estimation.

## Downstream Policy Performance and Limitations

Despite high-fidelity conflict detection, ConflictLens struggled to translate these detections into correct generative behaviors. We measured policy adherence accuracy by comparing the system's final action against the human-annotated expected policy for each case.

*   **System A (Baseline) Policy Accuracy:** 23.7% (28/118)
*   **System D (ConflictLens) Policy Accuracy:** 22.9% (27/118)

ConflictLens performed no better than the standard RAG baseline, which naively defaults to a `NORMAL_ANSWER` routing 100% of the time. 

### Table 2: System Action Distribution
| Policy Action | System A (Baseline) | System D (ConflictLens) |
|---------------|---------------------|--------------------------|
| **NORMAL_ANSWER** | 118 (100.0%) | 77 (65.3%) |
| **ABSTAIN_OR_UNCERTAIN** | 0 (0.0%) | 41 (34.7%) |
| **PRESENT_CONFLICT** | 0 (0.0%) | 0 (0.0%) |
| **ADDITIONAL_RETRIEVAL** | 0 (0.0%) | 0 (0.0%) |

**Core Limitation:** 
The primary driver of the low policy accuracy is the architecture's inability to gracefully route to `PRESENT_CONFLICT`. Out of 118 cases in the test benchmark, System D produced `PRESENT_CONFLICT` exactly 0 times. 

Analysis of the framework's internal routing reveals that the trust estimator strongly suppresses confidence scores when faced with highly symmetric conflicts (e.g., a 1-vs-1 contradiction). While the underlying evidence graph accurately detects the conflict (yielding the 0.905 F1), the suppressed trust score prevents the Orchestrator from surpassing the required `tau_trust` threshold necessary to affirmatively present the conflict to the user. Instead, the system defaults to either ignoring the conflict (`NORMAL_ANSWER`) or defensively aborting the generation entirely (`ABSTAIN_OR_UNCERTAIN`).

### Future Work
Our empirical findings clearly decouple detection capability from resolution strategy. Future iterations of ConflictLens must redesign the trust estimator and downstream policy router to better support symmetric contradictions, allowing the system to capitalize on its strong conflict-detection graph.

---

## Author Guidelines (Internal Reference Only)

### Claims we can safely make:
*   ConflictLens effectively detects contradictions in retrieved evidence (Recall: 0.969, F1: 0.905).
*   The Phase 1/2 evidence graph successfully maps contradictory statements across a variety of conflict types (Numerical, Temporal, Semantic, Authority, Version).
*   Rule-based policy routing underperformed, failing to consistently match human-expected conversational behaviors (Accuracy: 22.9%).
*   On the evaluated benchmark, the framework produced `PRESENT_CONFLICT` exactly 0 out of 118 times, defaulting instead to `NORMAL_ANSWER` or `ABSTAIN_OR_UNCERTAIN`.
*   System D exhibited defensive abstention behaviors (34.7% of cases) completely absent in the standard RAG baseline.

### Claims we must not make:
*   Do **NOT** claim ConflictLens resolves or successfully handles contradictory evidence.
*   Do **NOT** claim the architecture is "mathematically incapable" of producing `PRESENT_CONFLICT`. (It is mathematically possible under highly asymmetric evidence distributions; it simply occurred 0 times on this specific 1-vs-1 heavy benchmark).
*   Do **NOT** characterize `tau_severity=0.00` and `tau_trust=0.23` as universally optimal thresholds; they are merely the best-fit boundaries for this specific, frozen version of the architecture based on the Dev set.
*   Do **NOT** imply that a high detection F1 score equates to a high-quality end-user conversational experience.
