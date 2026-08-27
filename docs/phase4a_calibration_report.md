# Phase 4A Calibration Report

**Timestamp:** 2026-08-26T15:46:02.831015Z

## Calibration Dataset
- **Split Used:** Track 1 Dev Split
- **Number of Cases:** 30
- **SHA-256 Hash:** `b8b9c9992852b851d6edd05abe727de0f71dd908b588f68810b570b55647774e`
- **Test Set Access:** NONE. Verified that `track1_test.jsonl` was not loaded.
- **Track 2/3 Access:** NONE. Verified that `track2_real_pilot.jsonl` and `track3_metamorphic.jsonl` were not loaded.

## Calibrated Thresholds
- `tau_severity`: **0.58**
- `tau_trust`: **0.7**
- **Configuration Version:** v1.0-frozen

## Calibration Procedure
1. Loaded exactly 30 cases from `track1_dev.jsonl`.
2. Extracted predicted `severity` from Phase 2 `ConflictIntelligenceEngine` for cases where `conflict_exists == True`.
3. Passed scores to `ThresholdCalibrator.calibrate()`.
4. Extracted correctness labels to trigger standard precision-targeted trust threshold selection.
5. Saved output to `config/thresholds.json`.

*Phase 4A completed successfully without Test data contamination.*
