# Phase 4 Methodology Decision & Repair Audit

**Date:** 2026-08-27
**Status:** Pristine Benchmark Restored (Track 1 = 30 Dev + 118 Test, Track 3 = 294 Metamorphic).

## 1. Is genuine Phase 4A calibration possible with the frozen code?
Yes, but not using the frozen `ThresholdCalibrator.calibrate()` method. Because the `Phase3Orchestrator` allows dynamically passing `tau_severity` and `tau_trust` during initialization, and because `ThresholdCalibrator.load_configuration()` blindly reads `config/thresholds.json`, we can calculate mathematically rigorous thresholds using an external evaluation script and simply write them to the JSON file, completely avoiding any modifications to `src/conflictlens`.

## 2. What exact Dev-set quantities are available for calibration?
We have exactly **30 cases** in the pristine `track1_dev.jsonl` split. We can run these 30 cases through the frozen `ConflictIntelligenceEngine` to extract the internal continuous variables: `severity` (from conflict groups) and `trust_score` (from ranked evidence). 

## 3. Is the current ThresholdCalibrator implementation scientifically valid?
**No.** The implementation in `src/conflictlens/engine/calibration.py` is an unscientific placeholder. It arbitrarily hardcodes `tau_trust = 0.7` and computes a naive arithmetic mean for `tau_severity`. It does not attempt to maximize Precision, Recall, F1, or policy adherence against ground truth.

## 4. Minimum defensible change outside `src/conflictlens` for calibration
**Create an external calibration script (`experiments/run_phase4a_calibration.py`).**
1. Read the 30 cases from `track1_dev.jsonl`.
2. Process them through the frozen `ConflictIntelligenceEngine` to get raw `severity` and `trust_score` values.
3. Perform a grid search (e.g., from 0.0 to 1.0) to find the threshold pair (`tau_severity`, `tau_trust`) that maximizes conflict detection F1 or policy adherence on these 30 Dev cases.
4. Write the mathematically optimal thresholds to `config/thresholds.json`. 
5. The frozen Phase 3 Orchestrator will automatically load these valid thresholds during Phase 4B execution.

## 5. Can we evaluate System D fairly without changing the benchmark or frozen framework?
**Yes.** As previously requested, we must measure the framework's failures honestly rather than engineering them away. If the frozen Phase 2 math inherently suppresses severity on symmetric 1-vs-1 conflicts, we will accept that limitation. If it triggers `ABSTAIN_OR_UNCERTAIN` instead of `PRESENT_CONFLICT`, that is a valid experimental outcome. We will not inject 3-vs-1 evidence topologies or remove "failing" cases.

## 6. What metrics can legitimately be reported?
Even if the framework struggles to reach certain policies, we can legitimately report:
1. **Detection Metrics (Phase 1/2):** Precision, Recall, and F1 on whether a conflict was flagged.
2. **Policy Adherence:** Accuracy of System D's selected policy vs. the benchmark's `expected_policy`.
3. **Generative Answer Quality (Phase 3):** Using the Ollama-based paired methodology and the 5-dimension rubric (Factual Correctness, Evidence Grounding, Conflict Handling, Uncertainty/Calibration, Overall Quality), allowing us to measure whether System D's defensive abstentions are qualitatively safer than System A's hallucinated certainty.

## Conclusion & Next Steps
We will not proceed with the 148-case Phase 4B experiment until we have executed a genuine Phase 4A calibration on the pristine 30-case Dev set using an external grid-search script. I await your approval to implement `experiments/run_phase4a_calibration.py`.
