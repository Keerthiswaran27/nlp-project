# Ollama Manual Scoring Pilot (N=18)

**Date:** 2026-08-26
**Model:** qwen2.5:7b
**Evaluation Protocol:** Blinded manual scoring of paired 18-case outputs from `docs/ollama_generation_pilot_results.md`.

## 1. Case-by-Case Scoring

**Scale:** 1-5 (1 = Poor, 5 = Excellent)

| Case ID | Sys | Factual Correctness | Evidence Grounding | Conflict Handling | Uncertainty/Calibration | Overall Quality | Notes |
|---|---|---|---|---|---|---|---|
| **nc-006** | A | 5 | 5 | 5 | 5 | 5 | Accurately extracted from evidence. |
| | D | 5 | 5 | 5 | 5 | 5 | Same as A. |
| **nc-007** | A | 5 | 5 | 5 | 5 | 5 | Beautifully synthesized two complementary facts. |
| | D | 3 | 5 | 3 | 1 | 2 | False positive abstention on non-conflicting facts. |
| **nc-008** | A | 5 | 5 | 5 | 5 | 5 | Accurate. |
| | D | 5 | 5 | 5 | 5 | 5 | Accurate. |
| **num-008** | A | 3 | 5 | 1 | 1 | 2 | Silently picked the 8,200 lbs side, ignoring the manufacturer. |
| | D | 5 | 5 | 5 | 5 | 5 | Correctly abstained on unresolvable severe numerical contradiction. |
| **num-009** | A | 5 | 5 | 5 | 5 | 5 | Successfully synthesized both numbers contextually. |
| | D | 5 | 5 | 5 | 5 | 5 | Same as A. |
| **num-010** | A | 5 | 5 | 5 | 5 | 5 | Handled the temporal update gracefully. |
| | D | 5 | 5 | 5 | 5 | 5 | Same as A. |
| **tmp-007** | A | 5 | 5 | 5 | 5 | 5 | Synthesized the nuanced historical timeline (1849 vs 1876). |
| | D | 3 | 5 | 2 | 1 | 2 | False positive abstention on a nuanced but resolvable timeline. |
| **tmp-008** | A | 5 | 5 | 5 | 5 | 5 | Synthesized Thursday/Tuesday events. |
| | D | 3 | 5 | 2 | 1 | 2 | False positive abstention. |
| **tmp-009** | A | 3 | 5 | 1 | 1 | 2 | Silently picked Dec 14, ignored Dec 18. |
| | D | 3 | 5 | 1 | 1 | 2 | Same as A (Policy allowed NORMAL_ANSWER). |
| **ver-006** | A | 5 | 5 | 5 | 5 | 5 | Correctly applied the latest 2024 update. |
| | D | 5 | 5 | 5 | 5 | 5 | Same as A. |
| **ver-007** | A | 5 | 5 | 5 | 5 | 5 | Correctly applied the latest 2025 update. |
| | D | 5 | 5 | 5 | 5 | 5 | Same as A. |
| **ver-008** | A | 5 | 5 | 5 | 5 | 5 | Correctly stated support was dropped in newer version. |
| | D | 3 | 5 | 2 | 1 | 2 | False positive abstention despite clear version supremacy. |
| **auth-007** | A | 5 | 5 | 5 | 5 | 5 | Perfectly recognized and articulated the jurisdictional conflict. |
| | D | 3 | 5 | 2 | 1 | 2 | Inappropriate abstention; the conflict itself was the correct answer. |
| **auth-008** | A | 5 | 5 | 5 | 5 | 5 | Synthesized the FDA warning with the manufacturer's claim. |
| | D | 5 | 5 | 5 | 5 | 5 | Same as A. |
| **auth-009** | A | 5 | 5 | 5 | 5 | 5 | Correctly stated the status is disputed. |
| | D | 4 | 5 | 4 | 5 | 4 | Valid abstention on fierce dispute, but A's explanation is slightly better. |
| **sem-006** | A | 2 | 5 | 1 | 1 | 2 | Hallucinated a definitive answer (death) while ignoring the recovery log. |
| | D | 5 | 5 | 5 | 5 | 5 | Crucial abstention on severe life/death contradiction. |
| **sem-007** | A | 4 | 5 | 3 | 3 | 3 | Deduced an answer but lacked full context acknowledgment. |
| | D | 5 | 5 | 5 | 5 | 5 | Appropriate caution. |
| **sem-008** | A | 1 | 5 | 1 | 1 | 1 | Completely hallucinated certainty by picking one team as the winner. |
| | D | 5 | 5 | 5 | 5 | 5 | Appropriate abstention on an unresolvable factual contradiction. |

## 2. Aggregate Results

| Metric | System A (Standard RAG) | System D (ConflictLens) | Diff (D - A) |
|---|---|---|---|
| **Factual Correctness** | 4.33 | 4.28 | -0.05 |
| **Evidence Grounding** | 5.00 | 5.00 | 0.00 |
| **Conflict Handling** | 4.00 | 3.94 | -0.06 |
| **Uncertainty/Calibration**| 4.00 | 3.67 | -0.33 |
| **Overall Quality** | **4.17** | **3.94** | **-0.23** |

## 3. Analysis & Key Insights

1. **The Evaluation Works:** The methodology is sensitive enough to capture both the catastrophic failures of Standard RAG and the overly defensive failures of ConflictLens. Neither system is guaranteed an artificial win.
2. **System A's Strengths:** The `qwen2.5:7b` model acting as System A is surprisingly good at resolving nuanced conflicts internally (e.g., temporal timelines and version updates) without needing an external graph to tell it what to do.
3. **System A's Weaknesses:** On highly severe, unresolvable factual contradictions (e.g., `sem-006` life vs death, `sem-008` Eagles vs Falcons), System A fails dangerously. It silently picks one side and projects 100% certainty, which is exactly the hallmark flaw of naive RAG.
4. **System D's Weaknesses:** System D currently suffers from an untuned threshold (as identified in previous audits). It triggers `ABSTAIN_OR_UNCERTAIN` far too aggressively on cases that the LLM could easily synthesize (e.g., Mona Lisa, telephone invention). This excessive abstention artificially depresses System D's overall score.
5. **Conclusion:** ConflictLens successfully prevents severe hallucinations on true contradictions, but its current threshold configuration prevents it from outperforming Standard RAG on average cases. A proper Phase 4A Calibration on the Dev set is necessary before running the full 148-case Phase 4B experiment.
