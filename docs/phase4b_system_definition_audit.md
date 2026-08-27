# Phase 4B System Definition Audit

**Date:** 2026-08-26  
**Status:** AUDIT COMPLETE — Awaiting execution approval.

This document verifies the exact implementation of Systems A, B, C, and D based on the actual frozen source code in `src/conflictlens/engine/orchestrator_v2.py` and its dependencies. It ensures that no ground truth is passed to the models, baselines are genuine, and evaluations remain statistically fair.

## 1. System Component Mapping

The frozen `Phase3Orchestrator` implements the four systems precisely as follows:

| System | Input | Components Used | Components Disabled / Bypassed | System Role / Status |
|:---|:---|:---|:---|:---|
| **A** | Initial Track 1 `evidence_chunks` | `PromptBuilder`, `GenerationLLMProvider` | `ConflictIntelligenceEngine` (Phase 1+2), `AdaptiveResponsePolicy` (Phase 3) | **Genuine Baseline** (Normal RAG). Fully blind to conflicts. Output policy defaults to `NORMAL_ANSWER`. |
| **B** | Initial Track 1 `evidence_chunks` | `ConflictIntelligenceEngine`, `PromptBuilder`, `GenerationLLMProvider` | `AdaptiveResponsePolicy` (Decision forced to `NORMAL_ANSWER`) | **Ablation Baseline** (Conflict Detector without Policy). Returns raw conflict predictions for evaluation, but does not alter generative behavior. |
| **C** | Initial Track 1 `evidence_chunks` | `ConflictIntelligenceEngine`, `AdaptiveResponsePolicy`, `PromptBuilder`, `GenerationLLMProvider` | `Additional Retrieval` (If triggered, forced to `ABSTAIN_OR_UNCERTAIN`) | **Primary ConflictLens Baseline**. Adaptive conflict handling on fixed inputs. |
| **D** | Initial Track 1 `evidence_chunks` + `mock_additional_chunks` via Custom Retriever | All Components, plus `is_second_round=True` logic | None | **Full ConflictLens System**. |

## 2. Component API Verification

I have audited the existing frozen repository. The following components exist and function exactly as required:
1. **Normal RAG Answer Generator:** Exists. `Phase3Orchestrator` under `system_config="A"` routes directly to `PromptBuilder(..., decision="NORMAL_ANSWER")` and `GenerationLLMProvider`. No mock baseline needs to be invented.
2. **Phase 1 & 2 API:** Exists. Wrapped in `ConflictIntelligenceEngine.process(query, chunks)`. It outputs a `ConflictReport` containing raw detections.
3. **Phase 3 API:** Exists. `AdaptiveResponsePolicy.evaluate(report, is_second_round)`. Evaluates the `ConflictReport` and outputs a `PolicyDecision`.
4. **Orchestration:** Exists. `Phase3Orchestrator` manages the end-to-end routing.

## 3. Evaluation Principles (Strict Adherence)

1. **System Prediction:** The `Phase3Orchestrator` will execute on the `evidence_chunks` and return an `ExperimentResultSchema`.
2. **Benchmark Ground Truth:** The `experiments/run_phase4b.py` harness will only read ground-truth labels *after* the `ExperimentResultSchema` is generated. **Zero ground-truth labels are passed into the `Phase3Orchestrator`.**
3. **Evaluation Metrics:** Evaluator logic will remain totally separate, analyzing the `ExperimentResultSchema` outputs against the JSONL labels using `evaluation.py` and `statistical_tools.py`.

## 4. Explaining the Comparisons

The evaluation will yield specific, methodologically sound claims:

- **System A vs System C (The Effect of Adaptive Conflict Handling):** 
  Since A and C receive the exact same initial evidence, comparing them isolates the benefit of detecting conflicts and adaptively changing the generative prompt (e.g., `PRESENT_CONFLICT`) versus blindly answering.
  
- **System B vs System C (The Effect of Adaptive Policy beyond Detection):** 
  System B detects the conflict but does nothing about it (generates normally). System C detects it and adapts its prompt. Comparing generative answer quality between B and C isolates the value of Phase 3 (the policy).
  
- **System C vs System D (The Effect of Additional Retrieval):** 
  System C is forced to `ABSTAIN` on low-trust fringe claims because it cannot retrieve more. System D triggers mock retrieval to find scientific consensus. Comparing their success rates isolates the value of the dynamic second-round retrieval.

---
**Audit Complete.** The frozen repository provides exactly the infrastructure required for the Phase 4B evaluation without inventing missing components. No benchmark data was modified, and Phase 4B has not yet been executed.
