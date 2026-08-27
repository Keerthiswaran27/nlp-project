# Evaluation Pilot Methodology Implementation Plan

## Goal
Abandon the biased reconstructed benchmark and establish a scientifically defensible evaluation methodology using a 20-case pilot. This pilot compares a standard RAG baseline (System A) with the full ConflictLens pipeline (System D).

## Open Questions
- Since the environment does not have an `OPENAI_API_KEY` for `GenerationLLMProvider` to use an LLM-as-a-judge, I will implement a lightweight heuristic-based judge (e.g., checking for the presence of contrasting keywords and source citations) for the "Final answer quality" metrics during this pilot. Is this acceptable to validate the methodology?

## Case Selection Rule (20 Cases)
To ensure the pilot is representative and entirely independent of expected outcomes or framework capabilities, we will deterministically select:
- The first 3 cases of each conflict type from `track1_test.jsonl` (NO_CONFLICT, NUMERICAL, TEMPORAL, VERSION, AUTHORITY, SEMANTIC) -> 18 cases.
- The first 2 cases of `track2_real_pilot.jsonl` (real-world cases).
- Total: 20 cases.

## Experimental Systems
- **System A (Standard RAG Baseline):** Passes the top-K evidence directly into the LLM prompt without any conflict detection or adaptive policy.
- **System B (ConflictLens Full Pipeline):** Passes the evidence through Phase 1 (extraction), Phase 2 (graph trust/severity), and Phase 3 (adaptive policy and routing). In code, this corresponds to `system_config="D"`.

*Crucially, both systems receive exactly the same initial evidence array.*

## Evaluation Metrics

### 1. Conflict Detection (System B only)
Evaluates Phase 1 & 2's ability to accurately detect conflicts against the benchmark ground truth.
- **Precision:** True Positive / (True Positive + False Positive)
- **Recall:** True Positive / (True Positive + False Negative)
- **F1-Score:** 2 * (Precision * Recall) / (Precision + Recall)
- **Per-Type Accuracy:** Detection rate across NUMERICAL, TEMPORAL, etc.

### 2. Final Answer Quality (Systems A & B)
Evaluates the final generated text on a 1-5 scale (using the heuristic judge for the pilot) across:
- **Conflict Acknowledgment:** Did the system explicitly state there was a conflict?
- **Evidence Faithfulness:** Is the output grounded in the provided chunks?
- **Correct Handling:** Did it appropriately contrast contradictory claims or resolve them?
- **Appropriate Uncertainty:** Did it abstain or express uncertainty when trust was low?
- **Overall Answer Quality:** Holistic score.

## Proposed Changes
### [NEW] experiments/run_evaluation_pilot.py
A standalone script that:
1. Loads the 20 deterministic cases.
2. Runs System A and System D on each case using the frozen Phase 1/2/3 code.
3. Computes the detection metrics (Precision, Recall, F1).
4. Computes the final answer quality metrics using a heuristic evaluator.
5. Outputs the results to a JSON file.

### [NEW] docs/evaluation_pilot_methodology.md
A formal report detailing the case selection rule, the baseline configuration, and the evaluation criteria to prove methodological validity.

### [NEW] docs/evaluation_pilot_results.md
A final report summarizing the outcomes of the 20-case pilot, comparing System A and System B side-by-side.

## Verification Plan
- Run the pilot script.
- Verify that both systems receive identical inputs.
- Verify that System A can win if System B fails (e.g., if System B crashes trust and abstains unnecessarily, System A's naive answer might score higher in faithfulness).
