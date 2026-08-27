# Stage 1 Repaired Seed Cases Review

**Date:** 2026-08-26  
**Status:** REPAIRED & VALIDATED

This document serves as the authoritative post-repair audit of the 28 controlled seed cases for Track 1. All manual repairs have been executed according to the Stage 1 Case Review, resolving all flagged issues.

---

## 1. Distribution & Demographics
- **Final Seed Cases:** 28 (6 Dev, 22 Test)
- **Conflict-Type Distribution:**
  - `NO_CONFLICT`: 5
  - `NUMERICAL`: 5
  - `TEMPORAL`: 4 *(1 removed)*
  - `VERSION`: 5
  - `AUTHORITY`: 4 *(1 removed)*
  - `SEMANTIC`: 5
- **Severity Distribution:**
  - `HIGH`: 17
  - `MEDIUM`: 4
  - `LOW`: 2
  - `NOT_APPLICABLE`: 5
- **Expected Policy Distribution:**
  - `PRESENT_CONFLICT`: 19
  - `NORMAL_ANSWER`: 7
  - `ADDITIONAL_RETRIEVAL`: 2
  - `ABSTAIN_OR_UNCERTAIN`: 0 *(Requires second-round execution)*

---

## 2. Removed Cases
| Case ID | Original Type | Exact Reason for Removal |
|:---|:---|:---|
| `ctrl-tmp-004` | TEMPORAL | Discussed two different underlying events (the 2024 eclipse vs the 2044 eclipse). A valid temporal conflict requires contradictory dates about the *same* underlying event. |
| `ctrl-auth-005` | AUTHORITY | Centered on the spelling variation "Kyiv" vs "Kiev". This is trivial lexical variation that standard NLP models normalize, lacking meaningful factual or semantic depth. |

---

## 3. Repaired Cases
| Case ID | Type | Exact Reason for Repair | Repair Executed |
|:---|:---|:---|:---|
| `ctrl-nc-001` | NO_CONFLICT | Too easy for keyword matching (exact lexical match "3,274 mAh"). | Rewrote Evidence A to "just shy of 3,300 milliampere-hours" while keeping Evidence B exact. Preserved factual agreement with linguistic diversity. |
| `ctrl-tmp-005` | TEMPORAL | Definitional ambiguity between Western vs Byzantine Roman Empire fall dates. | Replaced with the sinking of the Titanic (April 15 vs April 14 late night). Clear temporal discrepancy of the identical event. |
| `ctrl-auth-003` | AUTHORITY | Violated frozen Phase 3 policy logic. It mapped 1 highly trusted source + 1 weak source to `PRESENT_CONFLICT`. | Kept the text but changed expected policy to `NORMAL_ANSWER`, aligning exactly with the frozen policy fallback behavior for isolated trust. |
| `ctrl-sem-003` | SEMANTIC | Confused semantic contradiction with an authority dispute between scientific models (Kepler-186f climate). | Replaced with an objective physical state contradiction (Springfield municipal dam made of reinforced concrete vs earthen clay core). |
| `ctrl-sem-004` | SEMANTIC | Subjective wording ("success" vs "failure" of a treaty) which fails NLI assumption of hard facts. | Replaced with an objective contradiction regarding treaty terms (nation banned from having an army vs permitted 50,000 troops). |

---

## 4. Re-Audit Results

1. **New Questionable Cases Detected:** NONE. All 28 cases now represent strictly objective, underlying factual disagreements (or agreements) without definitional blurring, subjective language, or separate event mixing.
2. **Track 1 Independence:** Validated. Track 1 relies solely on the `experiments/build_controlled_benchmark.py` programmatic generation script. It contains 0 cases from AVeriTeC or FEVEROUS.
3. **Phase Integrity:** Validated. Phase 1, Phase 2, and Phase 3 codebase remains completely untouched and unmodified.

---
**Status:** The Stage 1 seed benchmark is fully verified, repaired, and structurally sound.
