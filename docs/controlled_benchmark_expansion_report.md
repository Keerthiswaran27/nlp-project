# Controlled Benchmark Expansion Report (Stage 2)

**Date:** 2026-08-26  
**Status:** STAGE 2 EXPANSION COMPLETE

This document reports the successful Stage 2 expansion of the Track 1 controlled benchmark to approximately N=150 cases, maintaining strict adherence to the approved ConflictLens methodology and evaluation schema.

---

## 1. Expansion Overview
- **Total Cases (Final N):** 148
- **Dev/Test Split:** 30 Dev / 118 Test (strictly disjoint)
- **Track 3 (Metamorphic) Size:** 294 cases (3 deterministic transformations applied exclusively to the 98 Track 1 Test CONFLICT cases).

## 2. Demographic Distributions

**Conflict-Type Distribution (Highly Balanced):**
- `NO_CONFLICT`: 25
- `NUMERICAL`: 25
- `TEMPORAL`: 24
- `VERSION`: 25
- `AUTHORITY`: 24
- `SEMANTIC`: 25

**Severity Distribution:**
- `HIGH`: 74
- `MEDIUM`: 36
- `LOW`: 13
- `NOT_APPLICABLE`: 25 (Reserved for NO_CONFLICT controls)

**Policy Action Distribution:**
- `PRESENT_CONFLICT`: 110
- `NORMAL_ANSWER`: 35 (25 `NO_CONFLICT`, plus low-severity/low-trust cases like `num-004` and `auth-008`)
- `ADDITIONAL_RETRIEVAL`: 3 (High severity, low-trust fringe claims requiring consensus mock-chunks)
- `ABSTAIN_OR_UNCERTAIN`: 0 (Mathematically unreachable in a single-pass System C baseline; intentionally omitted to preserve ground-truth realism).

## 3. Validation & Quality Checks
- [x] **Pydantic Schema Validation:** 100% Passed.
- [x] **Duplicate ID / Evidence Check:** 100% Passed. All 148 cases are distinct.
- [x] **Dev/Test Leakage:** 100% Passed. Dev and Test sets are disjoint. Generating script specifically allocates exactly 5 items per class to Dev and the remainder to Test.
- [x] **Mock Retrieval Integrity:** All 3 `ADDITIONAL_RETRIEVAL` cases (`num-003`, `tmp-003`, `auth-011`) possess properly populated `mock_additional_chunks` containing scientific/medical consensus data without explicitly leaking the prompt answer.
- [x] **Expected Policy Integrity:** Expected policies perfectly mirror the frozen Phase 3 fallback logic.

## 4. Examples of Newly Constructed Cases

**Example 1: Semantic Diversity (No simple keywords)**
- *Query:* Did the patient survive the surgery?
- *Evidence A:* "The medical logs indicate the patient made a full recovery following the procedure." (Hospital Records)
- *Evidence B:* "The autopsy report confirms the patient died on the operating table." (Coroner Report)
- *Rationale:* Objective state contradiction (recovery vs death) without using simple negations like "did not survive".

**Example 2: Authentic Negative Controls (NO_CONFLICT)**
- *Query:* What is the largest mammal on Earth?
- *Evidence A:* "Reaching lengths of over 100 feet, the Antarctic blue whale is the largest animal ever known."
- *Evidence B:* "The blue whale dwarfs all other living mammals in sheer size and mass."
- *Rationale:* Linguistically distinct formulations of identical facts.

**Example 3: Low-Severity Numerical**
- *Query:* What is the distance of the marathon?
- *Evidence A:* "The course is an officially certified 42.195 kilometers."
- *Evidence B:* "My GPS watch tracked the run at exactly 42.2 km."
- *Rationale:* Evaluates the severity scaling logic rather than binary detection.

## 5. Research Integrity Confirmations

1. **Ground-Truth Independence:** The expanded Track 1 benchmark is 100% independent. The labels are exclusively defined by the Python construction specification (`build_controlled_benchmark.py`). It contains absolutely zero AVeriTeC, FEVEROUS, AI annotations, or ConflictLens predictions.
2. **AVeriTeC Isolation:** Track 2 remains exclusively the 30-case AVeriTeC pilot. It was completely untouched during this expansion.
3. **Phase Integrity:** The core Phase 1, Phase 2, and Phase 3 architectures remain 100% unmodified and untouched.

---
**Status:** The expanded benchmark is fully generated and validated. 
**Phase 4B / System A/B/C/D Evaluation:** NOT EXECUTED.
**Benchmark Sealed:** FALSE.
