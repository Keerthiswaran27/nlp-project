# Phase 4B Final Evaluation Report
**Date:** 2026-08-27
**Model:** qwen2.5:7b (Temperature=0)
**Thresholds:** tau_severity=0.00, tau_trust=0.23 (Phase 4A Dev-set calibration)
**Test Set:** 118 pristine Track 1 Test cases

## 1. Detection Metrics (System D, Phase 1/2)
| Metric | Value |
|---|---|
| TP | 95 |
| FP | 17 |
| FN | 3 |
| TN | 3 |
| Precision | 0.848 |
| Recall | 0.969 |
| F1 | 0.905 |

## 2. Per-Conflict-Type Detection F1 (Macro-F1)
| Conflict Type | F1 |
|---|---|
| ConflictType.NO_CONFLICT | 0.000 |
| ConflictType.NUMERICAL | 0.947 |
| ConflictType.TEMPORAL | 0.973 |
| ConflictType.VERSION | 1.000 |
| ConflictType.AUTHORITY | 1.000 |
| ConflictType.SEMANTIC | 1.000 |
| **Macro-F1** | **0.820** |

## 3. Severity Correlation
Pearson r(ground-truth conflict ∈ {0,1}, predicted severity): **0.348**

## 4. Policy Adherence Accuracy
| System | Correct | Total | Accuracy |
|---|---|---|---|
| A | 28 | 118 | 0.237 |
| B | 27 | 117 | 0.231 |
| C | 27 | 118 | 0.229 |
| D | 27 | 118 | 0.229 |

## 5. Policy Confusion Matrix (System D)
| Expected \ Predicted | ABSTAIN_OR_UNCERTAIN | ADDITIONAL_RETRIEVAL | NORMAL_ANSWER | PRESENT_CONFLICT |
|---|---|---|---|---|
| ABSTAIN_OR_UNCERTAIN | 0 | 0 | 0 | 0 |
| ADDITIONAL_RETRIEVAL | 1 | 0 | 0 | 0 |
| NORMAL_ANSWER | 1 | 0 | 27 | 0 |
| PRESENT_CONFLICT | 39 | 0 | 50 | 0 |

## 6. Policy Action Counts
| System | NORMAL_ANSWER | PRESENT_CONFLICT | ADDITIONAL_RETRIEVAL | ABSTAIN_OR_UNCERTAIN |
|---|---|---|---|---|
| A | 118 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| B | 117 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| C | 77 (65.3%) | 0 (0.0%) | 0 (0.0%) | 41 (34.7%) |
| D | 77 (65.3%) | 0 (0.0%) | 0 (0.0%) | 41 (34.7%) |

## 7. System A vs System D Paired Comparison
- System A always outputs NORMAL_ANSWER (bypasses ConflictLens).
- System D NORMAL_ANSWER rate: 77/118 (65.3%)
- System D ABSTAIN_OR_UNCERTAIN rate: 41/118 (34.7%)
- System D PRESENT_CONFLICT rate: 0/118 (0.0%)
- System D ADDITIONAL_RETRIEVAL rate: 0/118 (0.0%)

## 8. Missing / Failed Observations
The following (case_id, system_id) pairs were missing or failed:

- ('nc-009', 'B')

Note: nc-009/System B failed in Batch 001 with a RemoteDisconnected error and was preserved as recorded.

## 9. Limitations and Negative Results
- tau_severity=0.00 maximizes detection recall but means any non-zero conflict group triggers policy routing.
- The frozen Phase 2 trust estimator structurally suppresses trust on symmetric 1-vs-1 conflicts,
  preventing PRESENT_CONFLICT from being reached at reasonable tau_trust values.
- Policy adherence accuracy is low by design of the frozen architecture, not a bug.
- All results reflect the frozen Phase 1/2/3 implementation without any benchmark engineering.
