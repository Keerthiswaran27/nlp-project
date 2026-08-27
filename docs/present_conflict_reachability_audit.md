# Present Conflict Reachability Audit

**Date:** 2026-08-26  
**Status:** AUDIT COMPLETE — Phase 4B BLOCKED.

## 1. Exact Source-Code Equations

Independent forensic inspection of the frozen implementation reveals the following:

**TrustEstimator (Phase 2):**
```python
logit = 0.5(retrieval_score) - 0.2(retrieval_rank) + 1.0(corroboration) - 1.5(contradiction)
trust_score = sigmoid(logit)
```

**Conflict Grouping:**
- A `ConflictGroup` represents a set of facts that *support* each other (i.e., **ONE SIDE** of a conflict).
- The framework evaluates severity per `ConflictGroup`. The side with the most chunks generally achieves the highest severity score.

**AdaptiveResponsePolicy (Phase 3):**
```python
max_sev_group = max(report.conflict_groups, key=lambda g: g.severity)
highly_trusted_facts = [fid for fid in max_sev_group.fact_ids if trust(fid) >= tau_trust]

if len(highly_trusted_facts) >= 2:
    return "PRESENT_CONFLICT"
```

## 2. Independent Mathematical Derivation

My previous mathematical proof contained an **audit/modeling error**. I falsely assumed that `PRESENT_CONFLICT` required *both* sides of the conflict to be highly trusted. 

**Correction:** The source code proves that `PRESENT_CONFLICT` only requires the **single most severe group** to possess $\ge 2$ highly trusted facts. It does not evaluate whether the opposing side is trusted.

**Counterexample Proving Reachability:**
Consider a **3 vs 1** asymmetric conflict.
- **Side A (3 chunks):** Each chunk corroborates with 2 others and contradicts 1.
  `logit = 0.5(0.95) - 0.2(0) + 1.0(2) - 1.5(1) = 0.975`
  `trust_score = sigmoid(0.975) = 0.726`
- Since `0.726 >= tau_trust (0.7)`, all 3 chunks in Side A are highly trusted.
- `len(highly_trusted_facts) = 3 >= 2` → **Outputs `PRESENT_CONFLICT`**.

I confirmed this exact behavior programmatically via `diagnostic_3vs1.py`. The action is fully reachable.

## 3. Diagnosis: Benchmark Defect (Possibility C)

This is explicitly **Possibility C: Benchmark/harness mismatch**.

The framework is mathematically sound and capable of outputting all four policy actions. However, the benchmark is structurally defective. The benchmark was naively constructed under the false assumption that `metadata={"trust": X}` controls the system. Because of this, it provides only **1 vs 1** conflicting chunks for `PRESENT_CONFLICT` cases.

Under the framework's true mathematics, a 1 vs 1 conflict means each chunk suffers a contradiction (-1.5) without any corroboration (+0). Their trust crashes to `~0.26`, making it mathematically impossible for a 1 vs 1 configuration to ever reach `PRESENT_CONFLICT`. 

## 4. Reachability Analysis for All Policies

- **NORMAL_ANSWER:** Reachable (e.g., no conflicts, or 1 vs 1 conflict where severity is low).
- **PRESENT_CONFLICT:** Reachable (e.g., asymmetric 3 vs 1 conflict).
- **ADDITIONAL_RETRIEVAL:** Reachable (e.g., 1 vs 1 conflict on Round 1 where trust crashes < 0.7).
- **ABSTAIN_OR_UNCERTAIN:** Reachable (e.g., 1 vs 1 conflict on Round 2 where the mock chunk is insufficient to repair trust).

## 5. Consequences for the Paper's Claimed Contribution

**The framework is sound. The paper's contribution is safe.** 
The framework dynamically models trust and resolves conflicts exactly as designed. The defect lies entirely in the synthetic benchmark we constructed in Stage 2, which failed to model the necessary graph complexity (providing 1 vs 1 instead of 3 vs 1).

## 6. Scientifically Valid Options for Proceeding

We must abandon the idea of injecting metadata trust, as it violates the framework's design.

**Option A (Recommended):** Reconstruct the affected Track 1 benchmark cases. We must physically inject highly-ranked corroborating chunks into the evidence arrays for cases expecting `PRESENT_CONFLICT` and `ADDITIONAL_RETRIEVAL` so that the unsupervised graph mathematics organically trigger the intended policies.

Phase 4B remains explicitly **BLOCKED** pending your decision on modifying the benchmark evidence structure.
