# Controlled Benchmark Construction Report (STAGE 1: PILOT)

**Date:** 2026-08-26  
**Status:** UNSEALED — Phase 4B NOT EXECUTED

This document reports the successful construction of the Stage 1 Seed Benchmark for the ConflictLens evaluation redesign. The benchmark implements a highly controlled methodology where ground truth is known *by design*, entirely independent of AI predictions or external datasets.

## 1. Construction Methodology
The Stage 1 seed benchmark consists of manually authored, high-quality cases spanning all six ConflictLens conflict types. 
- **Linguistic Diversity:** Cases use varied syntax, vocabulary, and active/passive phrasing.
- **Complexity:** Conflicts are often embedded within longer context or combined with irrelevant distractor facts (e.g., agreeing on the movie's director but disagreeing on the composer).
- **Ground Truth Independence:** Ground truth labels (`conflict_exists`, `conflict_type`, `intended_severity`, `expected_policy`) are strictly defined by the benchmark author prior to any system evaluation.
- **Fairness:** Track 1 guarantees System A and System C receive the exact same initial text bytes.

## 2. Actual Case Counts (Track 1)
- **Total Seed Cases:** 30
- **Dev Split:** 6 cases (1 per class)
- **Test Split:** 24 cases (4 per class)

## 3. Actual Class Distribution (Track 1)
- `NO_CONFLICT`: 5
- `NUMERICAL`: 5
- `TEMPORAL`: 5
- `VERSION`: 5
- `AUTHORITY`: 5
- `SEMANTIC`: 5

## 4. Severity Distribution (Track 1)
- `LOW`: 3
- `MEDIUM`: 5
- `HIGH`: 17
- `NOT_APPLICABLE`: 5 (NO_CONFLICT cases)

## 5. Policy Distribution (Track 1)
- `NORMAL_ANSWER`: 6
- `PRESENT_CONFLICT`: 22
- `ADDITIONAL_RETRIEVAL`: 2
- `ABSTAIN_OR_UNCERTAIN`: 0

## 6. Track 3 Metamorphic Transformations
- **Total Cases:** 60 
- **Transformations Implemented:**
  - `ORDER_SWAP` (20 cases): Reverses Chunk 1 and Chunk 2. Assertion: All labels remain invariant.
  - `NOISE_INJECTION` (20 cases): Injects a deterministic sports-related distractor chunk. Assertion: All labels remain invariant.
  - `CONFLICT_RESOLUTION` (20 cases): Replaces the text of the second conflicting chunk with the first. Assertion: Conflict disappears, policy shifts to `NORMAL_ANSWER`.

## 7. Mock Retrieval Design
For the 2 cases expecting `ADDITIONAL_RETRIEVAL` policy, a `mock_additional_chunks` array was populated. System D will ingest this deterministic mock data during evaluation, preventing external internet retrieval from contaminating the controlled evaluation.

## 8. Validation Results
- [x] Schema validation passed (Pydantic).
- [x] No duplicate case IDs.
- [x] No Train/Test leakage (Track 3 cases reference their Track 1 parents correctly, Dev/Test sets are disjoint).
- [x] Track 2 (Real-World Pilot) remains completely untouched.
- [x] Phase 1/2/3 logic remains untouched.

## 9. Known Limitations
- The current case count (N=30 Track 1, N=60 Track 3) is a seed pilot meant to validate the pipeline. It is not yet the target N≈150.
- `ABSTAIN_OR_UNCERTAIN` is unrepresented in the seed policy distribution (requires construction of high-severity, universally low-trust evidence).

## 10. Final Confirmations
- **Final experiments (Phase 4B) were NOT run.**
- **The benchmark remains UNSEALED.**
