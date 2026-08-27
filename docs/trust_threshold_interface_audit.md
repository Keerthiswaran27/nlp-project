# Trust & Threshold Interface Audit

**Date:** 2026-08-26  
**Status:** AUDIT COMPLETE — Phase 4B BLOCKED due to architectural mismatch.

## 1. Trace of the Complete Trust Pipeline

I traced how "trust" flows from the benchmark into Phase 3. 

1. **Benchmark Schema:** Defines `metadata={"trust": X}`.
2. **RetrievedChunk:** Stores `metadata={"trust": X}` natively.
3. **Phase 1 (FactExtractor):** Extracts facts from chunks. **Crucially, it discards `metadata['trust']`.** It overwrites `fact.metadata` with `{"extraction_model": ..., "timestamp": ...}`. It preserves only `retrieval_score` and `retrieval_rank`.
4. **Phase 2 (TrustEstimator):** Computes `trust_score` purely via unsupervised logistic regression based on graph edges and retrieval metrics, **completely ignoring any metadata**.
5. **Phase 3 (AdaptiveResponsePolicy):** Compares `max_trust_in_group` against the calibrated `tau_trust`.

### Actual TrustEstimator Formula
```python
logit = (0.5 * retrieval_score) + (-0.2 * retrieval_rank) + (1.0 * corroboration) + (-1.5 * contradiction) + 0.0
trust_score = sigmoid(logit)
```

## 2. Benchmark Compatibility

**The Track 1 benchmark was constructed using a trust representation that the actual ConflictLens framework does not consume.**

The benchmark authors assumed that manually setting `metadata={"trust": 0.95}` would force the orchestrator to trust a piece of evidence. However, the real framework computes trust dynamically based on corroboration and contradiction.

## 3. Phase 4A Calibration Verification

- **Integrity Maintained:** `run_phase4a.py` strictly loaded only the 30-case Dev split. No Test data was touched.
- **Thresholds Generated:** `tau_severity = 0.58`, `tau_trust = 0.7`.
- **Finding:** Because `tau_trust` was calibrated to `0.7` to achieve high precision on correct labels, it set a mathematically rigorous bar that graph-computed trust scores must pass.

## 4. Case-by-Case Analysis & Mathematical Impossibility Proof

The frozen `TrustEstimator` penalizes contradictions heavily (-1.5) and rewards corroboration (+1.0). For a given chunk, the graph logic computes:
`logit = 0.475 + 1.0(corroborations) - 1.5(contradictions)`

**Why `PRESENT_CONFLICT` (num-008) is mathematically impossible:**
To trigger `PRESENT_CONFLICT`, Phase 3 requires at least one chunk on Side A and one chunk on Side B to BOTH exceed `tau_trust` (0.7), meaning both must have `logit > 0.847`.
Suppose Side A has $A$ chunks and Side B has $B$ chunks.
- For a chunk on Side A: `Corroborations = A - 1`, `Contradictions = B`
- For a chunk on Side B: `Corroborations = B - 1`, `Contradictions = A`

To satisfy the policy, we need:
1. `(A - 1) - 1.5B > 0.372` (Side A's required logit minus 0.475)
2. `(B - 1) - 1.5A > 0.372` (Side B's required logit minus 0.475)

Adding these two inequalities together yields:
`-0.5A - 0.5B - 2 > 0.744`
`-0.5(A + B) > 2.744`

Since the number of chunks $A$ and $B$ must be $\ge 0$, **this system of equations has no solution.** It is strictly mathematically impossible for the frozen `AdaptiveResponsePolicy` to *ever* output `PRESENT_CONFLICT` under this `TrustEstimator` design. When two sides contradict, they destroy each other's trust faster than corroboration can rebuild it.

**Why `ADDITIONAL_RETRIEVAL` (auth-011) fails on the second round:**
- Round 1 works correctly because `trust = 0.26 < 0.7`, triggering `ADDITIONAL_RETRIEVAL`.
- In Round 2, the benchmark provides exactly **1** mock chunk supporting one side.
- The supported side's new features: `corroboration = 1.0`, `contradiction = 1.0`.
- `logit = 0.5(0.95) - 0.2(rank) + 1.0(1.0) - 1.5(1.0) = -0.025`
- `trust_score = sigmoid(-0.025) ≈ 0.49`
- Because `0.49 < tau_trust (0.7)`, the highly trusted mock evidence STILL fails to convince the Phase 2 engine. 

## 5. Methodological Conclusion

We cannot override the trust scores, inject the metadata into Phase 3, or alter the `TrustEstimator` without breaking the scientific integrity of evaluating the frozen Phase 1/2/3 model.

### Recommended Scientifically Valid Repair: Option C
**We must redesign/remove the affected policy cases or report the Phase 4 evaluation as a failure.**
Because I have proven that it is mathematically impossible for the frozen architecture to output `PRESENT_CONFLICT`, Option A (reconstructing the benchmark with extra chunks) will not work. The architecture itself is flawed. 

Phase 4B remains explicitly **BLOCKED** until you decide whether to evaluate the framework as-is (and let it fail) or change the scope of the evaluation.
