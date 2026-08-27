# Ollama Pilot Threshold Audit

**Date:** 2026-08-26
**Subject:** Methodological audit of threshold loading and calibration in the 18-case Ollama Pilot.

## 1. Did the pilot load `config/thresholds.json`?
**Yes.** 
In `experiments/run_ollama_pilot.py`, System D is instantiated via `Phase3Orchestrator(system_config="D")`. Because `tau_severity` and `tau_trust` are not explicitly passed as arguments, `orchestrator_v2.py` dynamically delegates to `ThresholdCalibrator().load_configuration()`. 
When the script is executed from the repository root, the calibrator defaults to the relative path `config/thresholds.json`, successfully finding and loading the JSON artifact.

## 2. What exact thresholds were active in every case?
For every System D case evaluated in the Ollama pilot, the active thresholds were:
- **`tau_severity`:** 0.58
- **`tau_trust`:** 0.70

## 3. Was Phase 4A calibration performed on the pristine 30-case Dev split?
**No.** The thresholds used were not calibrated on the current, pristine Dev split. There are two major invalidating factors:

**A. Temporal Mismatch (Stale Artifact):** 
The `config/thresholds.json` file contains the metadata timestamp `1787759162.83` (August 25th). This artifact was generated during a previous session *before* the benchmark was fully purged and reconstructed. It was likely generated on a corrupted, decimated Dev split.

**B. Hardcoded Placeholder Calibration:** 
Even if it had been run on the pristine Dev split, the underlying implementation of `ThresholdCalibrator.calibrate()` in `src/conflictlens/engine/calibration.py` does not perform real statistical calibration. It is implemented as a placeholder:
```python
        tau_severity = sum(dev_severity_scores) / len(dev_severity_scores) if dev_severity_scores else 0.5
        tau_trust = 0.5 # Default fallback
        
        # Determine trust threshold targeting high precision on positive correctness
        if dev_correctness_labels and trust_features:
            # Placeholder: just take 0.7 if we had good labels, etc.
            tau_trust = 0.7 
```
The trust threshold (`0.70`) is literally hardcoded, and the severity threshold (`0.58`) is a naïve arithmetic mean of whatever severity scores happened to be in the corrupted Dev set at the time.

## 4. Why did the pilot behave as if the threshold was "untuned"?
The loaded placeholder values (`0.58` and `0.70`) function exactly like an untuned, overly aggressive default. 
Because the frozen Phase 2 TrustEstimator mathematically struggles to reach high severity and trust scores on perfectly symmetric 1-vs-1 conflicts (due to high contradiction penalties), an arbitrary `tau_trust = 0.70` practically guarantees that `AdaptiveResponsePolicy` will never find sufficient trust to break a tie. 
This directly causes the policy engine to fall through its `if max_trust_in_group < self.tau_trust:` block, resulting in the massive spike of false-positive `ABSTAIN_OR_UNCERTAIN` actions we observed in the manual scoring results.

## 5. Integrity Verification
- **Codebase:** `src/conflictlens` remains completely unmodified and frozen.
- **Benchmark:** The benchmark remains pristine. No cases were reconstructed, deleted, or altered.
- **Pilot Validity:** The pilot remains a valid methodological test of the infrastructure and LLM generation. However, because System D was executing with a hardcoded, uncalibrated `0.70` trust threshold, the qualitative results reflect an artificially hobbled System D.

## Conclusion
The pilot successfully loaded `config/thresholds.json`, but the artifact itself is a stale, hardcoded placeholder rather than a mathematically derived calibration from the pristine Dev set. The conclusion from `ollama_manual_scoring.md` stands: a rigorous, mathematically sound Phase 4A Calibration must be performed on the 30-case Dev split before System D can fairly compete against System A in the full Phase 4B experiment.
