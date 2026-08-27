# ConflictLens: Final Evaluation Results Summary

## Overview
This document summarizes the final experimental results for the ConflictLens framework (Phase 4B), evaluating its ability to detect evidentiary conflicts and dynamically adapt downstream generation policies. The evaluation was conducted on a pristine 118-case test set using the frozen Phase 1/2 architecture and a localized `qwen2.5:7b` LLM orchestrator. 

Methodological integrity was independently verified: Systems A (Standard RAG) and D (Full ConflictLens) received strictly identical initial evidence; the test split remained immutable; and generation was conducted without mocking or leaked ground-truth labels. Calibration of thresholds (`tau_severity=0.00`, `tau_trust=0.23`) was performed via grid-search explicitly optimized on a disjoint 30-case validation split.

## Key Findings

The results reveal a stark contrast between the framework's high competence in *detecting* conflicts and its systemic inability to *act* upon them reliably within the frozen policy layer.

### 1. Conflict Detection Performance
ConflictLens demonstrated strong capability in identifying conflicts across multiple evidentiary types. Because calibration optimized for maximum sensitivity (`tau_severity=0.00`), the framework successfully flagged nearly all contradictory inputs.

*   **Overall Detection F1:** 0.905
*   **Precision:** 0.848 | **Recall:** 0.969
*   **Macro-F1 (Across Conflict Types):** 0.820
    *   *Numerical:* 0.947 | *Temporal:* 0.973
    *   *Version:* 1.000 | *Authority:* 1.000 | *Semantic:* 1.000

*Finding: The Phase 1/2 evidence graph construction is highly effective at surfacing contradictions.*

### 2. Downstream Policy Adherence
Despite correctly detecting conflicts, the framework struggled severely to map those detections to appropriate downstream actions (`NORMAL_ANSWER`, `PRESENT_CONFLICT`, `ADDITIONAL_RETRIEVAL`, `ABSTAIN_OR_UNCERTAIN`).

*   **System D Accuracy:** 22.9% (27/118 correct)
*   **Baseline (System A):** 23.7% (28/118 correct)

System D performed no better than the standard RAG baseline (which always outputs `NORMAL_ANSWER`), confirming that the dynamic policy routing failed to meaningfully align with human-expected behaviors.

### 3. Policy Action Distribution & Limitations
An analysis of the policy confusion matrix reveals a structural limitation in the frozen architecture regarding how trust is estimated and thresholds are triggered. 

Out of 118 cases, System D outputted the following actions:
*   `NORMAL_ANSWER`: 65.3% (77/118)
*   `ABSTAIN_OR_UNCERTAIN`: 34.7% (41/118)
*   **`PRESENT_CONFLICT`: 0.0% (0/118)**
*   `ADDITIONAL_RETRIEVAL`: 0.0% (0/118)

**Crucial Limitation:** The trust estimator heavily suppresses trust scores on symmetric (e.g., 1-vs-1) evidentiary conflicts, which comprise this benchmark. While it is not mathematically impossible for the framework to output `PRESENT_CONFLICT` (which might occur under highly asymmetric topologies like 10 corroborating sources vs 1 conflicting source), it was empirically suppressed entirely on this benchmark layout, occurring exactly 0 times. Consequently, System D either bypassed the conflict entirely (`NORMAL_ANSWER`) or defaulted to aborting the response (`ABSTAIN_OR_UNCERTAIN`), wholly missing the intended goal of gracefully presenting the conflict to the user.

## Conclusion
ConflictLens succeeds as a high-recall conflict detection mechanism. However, its current frozen rule-based policy layer (specifically the severity/trust interplay) is insufficient for navigating symmetric contradictions. Future work must replace or redesign the trust estimator and policy router to successfully capitalize on the underlying detection capabilities.
