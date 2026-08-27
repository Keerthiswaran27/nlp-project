# Evaluation Pilot Methodology

**Date:** 2026-08-26
**Purpose:** Methodology/Infrastructure Validation

## 1. Objective
To determine whether we have a scientifically defensible way to demonstrate whether ConflictLens improves over standard RAG, abandoning the mathematically biased reconstructed benchmark. This pilot evaluates the infrastructure, data plumbing, and metrics calculation on 20 strictly selected cases.

*Important Note:* Because the environment has no external LLM API key, the generation step produces mocked outputs. Therefore, this pilot is explicitly an infrastructure validation and **not** evidence that ConflictLens outperforms Standard RAG.

## 2. Experimental Systems
Both systems receive exactly the same initial evidence chunks for every case.

- **System A (Standard RAG Baseline):** Bypasses all ConflictLens conflict detection and policy logic. Feeds the raw retrieved chunks directly into the generator prompt.
- **System D (Full ConflictLens Pipeline):** Processes evidence through Phase 1 extraction, Phase 2 graph construction (Trust/Severity), and Phase 3 Adaptive Policy (including mocked Additional Retrieval if triggered).

## 3. Case Selection Rule
We select exactly 20 cases using a deterministic, fixed rule that is fully independent of ConflictLens predictions or architectural flaws:
1. Load `track1_test.jsonl` (Controlled Benchmark Test Split).
2. Iterate and select the first 3 cases of each available conflict type: `NO_CONFLICT`, `NUMERICAL`, `TEMPORAL`, `VERSION`, `AUTHORITY`, `SEMANTIC`. (Total: 18 cases)
3. Load `track2_real_pilot.jsonl` (Real-World Benchmark).
4. Select the first 2 cases. (Total: 20 cases).

This rule preserves difficult and failing cases, preventing any selection bias or circular evaluation.

## 4. Evaluation Criteria

### Part 1: Automatic Detection Evaluation
Evaluates System D's internal Phase 1 & 2 detection against ground truth.
- **Precision:** `TP / (TP + FP)`
- **Recall:** `TP / (TP + FN)`
- **F1 Score:** `2 * (P * R) / (P + R)`
- **Macro-F1 (Conflict Type):** Average of F1 scores across individual conflict types.

### Part 2: Final Answer Evaluation (Human-in-the-Loop)
We decouple generation from automatic evaluation. Instead of using fragile keyword heuristics, the harness produces a structured evaluation sheet containing paired outputs from System A and System D.

A human or LLM judge will later evaluate each case for:
- Conflict acknowledgment
- Correct representation of conflicting evidence
- Faithfulness to supplied evidence
- Appropriate uncertainty
- Overall answer quality (1-5)

This approach guarantees that the RAG comparison is not reductively collapsed into a single automated number and that either system is free to win or lose based on substantive answer quality.
