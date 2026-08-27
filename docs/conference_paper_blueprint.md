# ConflictLens Conference Paper Blueprint

**Target Length:** 5–6 pages (IEEE two-column conference format)
**Status:** Planning Phase (Pre-Experiment)

## A. Final Paper Structure & B. Page Budget

| Section | Expected Length | Core Content |
| :--- | :--- | :--- |
| **Title & Authors** | 0.1 pages | "ConflictLens: A Conflict-Aware RAG Architecture..." |
| **Abstract & Keywords** | 0.25 pages | Summary of problem, proposed method, benchmark, and key results. |
| **I. INTRODUCTION** | 0.6–0.7 pages | The problem of conflicting evidence in RAG, the limitation of standard retrievers, the proposed ConflictLens solution, and a summary of contributions (RQ1-4). |
| **II. RELATED WORK** | 0.5–0.6 pages | RAG reliability, hallucination mitigation, knowledge conflicts, multi-document QA, NLI for factual consistency. |
| **III. PROPOSED METHODOLOGY** | 1.4–1.7 pages | **A. Overall Architecture**: Phase 1 Retrieval. <br>**B. Conflict Intelligence Engine**: Phase 2 Fact extraction, blocking, multi-detector NLI graph, Severity/Trust estimation. <br>**C. Adaptive Response Policy**: Phase 3 deterministic action mapping (NORMAL, PRESENT_CONFLICT, ADDITIONAL_RETRIEVAL, ABSTAIN). |
| **IV. EXPERIMENTAL SETUP** | 0.6–0.8 pages | **A. Benchmark Construction**: The benchmark will contain all defensible cases satisfying the predefined inclusion, provenance, and annotation criteria. A target of approximately 375 cases (75 Dev + 300 Test) is proposed based on the planned statistical analysis, but the final sample size will be determined by the number of valid cases that can be independently verified and annotated. <br>**B. Systems**: Ablations A (Standard), B (No Policy), C (No Add. Retr.), D (Full). <br>**C. Evaluation**: Factual Correctness, Faithfulness, LLM-Judge rubric. <br>**D. Statistical Evaluation**: McNemar's, Wilcoxon. |
| **V. RESULTS AND DISCUSSION** | 1.2–1.5 pages | **A. Main Performance (RQ1)**: A vs D Correctness/Faithfulness. <br>**B. Adaptive Policy (RQ2/RQ3)**: Policy accuracy and uncertainty rate. <br>**C. Cost and Latency (RQ4)**: Telemetry and trade-offs. <br>**D. Scalability**: Canonical blocking efficiency. |
| **VI. CONCLUSION** | 0.25–0.35 pages | Summary of benefits, methodological limitations, and future directions. |
| **REFERENCES** | ~0.6 pages | Key literature citations. |

---

## C. Required Experiments Before Writing Results

The following tasks MUST be completed before the "Results and Discussion" section can be drafted:

1.  **Manual Benchmark Population**: Frozen, independently annotated benchmark with sufficient sample size justified by formal power analysis.
2.  **Human Annotation**: Two independent annotators must complete the labels for conflict existence, severity, correctness, and expected policy.
3.  **Threshold Calibration**: `tau_severity` and `tau_trust` must be calibrated exclusively on the 75-case Dev set and frozen in `thresholds.json`.
4.  **Test Set Execution (Systems A-D)**: Execute the pipeline across the 300-case Held-out Test set for all four ablations.
5.  **LLM-as-a-Judge Evaluation**: Run the independent LLM judge to grade Factual Correctness, Faithfulness, Unsupported Claims, Conflict Acknowledgment, and Appropriate Uncertainty.
6.  **Human Validation**: 60-case (20%) human validation of the LLM Judge grades.
7.  **Scalability Test**: Run the isolated Canonical Blocker on synthetic sets of $N=10 \dots 200$ to record NLI call counts and runtime.
8.  **Statistical Analysis**: Run McNemar's and Wilcoxon tests to calculate p-values, confidence intervals, and effect sizes.

---

## D. Required Tables

*   **Table I: Benchmark Composition**: Cases by conflict type (NUMERICAL, TEMPORAL, etc.), domain, and source type (REAL vs. CONTROLLED).
*   **Table II: End-to-End Performance Comparison**: Systems A, B, C, and D across primary metrics (Factual Correctness, Faithfulness, Unsupported-Claim Rate, Conflict Acknowledgment, Abstention Rate).
*   **Table III: Cost and Latency Profile**: Mean, Median, and p95 latency (ms), total tokens, and estimated cost ($) per query for each System.
*   *(Optional) Table IV: Adaptive Policy Accuracy*: If statistically useful, a confusion matrix or classification report of Expected vs. Selected Actions for System D.

---

## E. Required Figures

*   **Figure 1: ConflictLens Architecture Workflow**: A visual flow diagram starting from Query $\rightarrow$ Initial Retrieval $\rightarrow$ Fact Extraction & Blocking $\rightarrow$ Conflict Detection $\rightarrow$ Severity/Trust $\rightarrow$ Adaptive Policy $\rightarrow$ Final Generation.
*   **Figure 2: Answer Quality Improvement**: Bar chart comparing Standard RAG (A) vs Full ConflictLens (D) on the 5 qualitative LLM-Judge rubrics.
*   **Figure 3: Blocking Scalability Curve**: Line graph comparing $O(N^2)$ Naive All-Pairs NLI calls vs. Canonical Blocking NLI calls as a function of the number of extracted facts.

---

## F. Claims That Are Currently Safe to Make

*We can write the Introduction, Related Work, and Methodology sections based on the frozen Phase 1-3 code:*
1.  Standard retrievers optimize for semantic similarity, not factual consistency, often surfacing contradictory evidence without warning the generator.
2.  ConflictLens successfully implements a deterministic, multi-modal conflict detection engine (Numerical, Temporal, Version, Authority, and Semantic via DeBERTa-v3).
3.  Canonical blocking strictly bounds the number of required NLI calls compared to naive all-pairs comparisons.
4.  The system enforces an interpretable, non-LLM policy threshold (`tau_severity`, `tau_trust`) to trigger bounded additional retrieval ($K+1 \dots 2K$) or abstention.

---

## G. Claims That Must Wait for Experimental Evidence

*DO NOT write these claims until the Phase 4B/C results exist:*
1.  "ConflictLens significantly improves factual correctness over Standard RAG." (Requires Table II + McNemar's p-value).
2.  "The adaptive policy accurately identifies the correct response strategy $X\%$ of the time." (Requires human ground-truth labels vs System D outputs).
3.  "Explicit conflict presentation reduces hallucinated claims." (Requires LLM Judge Unsupported-Claim metrics).
4.  "Additional Retrieval (System D) resolves $Y\%$ of high-severity conflicts that System C would otherwise abstain on."
5.  "The system operates with an acceptable latency overhead of $Z$ ms." (Requires Table III telemetry).
6.  "LLM-as-a-Judge aligns with human evaluators with a Cohen's Kappa of $K$."

---

## H. Remaining Methodological Risks

1.  **Semantic Conflict Sourcing**: Finding high-quality, naturally occurring (`REAL`) pure semantic conflicts may prove difficult, potentially forcing the benchmark to lean heavily on `CONTROLLED` mutations, which could limit real-world generalizability claims.
2.  **LLM Judge Bias**: The LLM Judge might penalize ConflictLens for being verbose (when presenting conflicts) or penalize Standard RAG for conciseness, requiring strict prompt engineering to evaluate solely on factual correctness and faithfulness.
3.  **Human Annotation Bottleneck**: Acquiring reliable human annotators for 375 cases to calculate actual Cohen's Kappa before the paper deadline. If human annotation fails, the paper's ground truth methodology is compromised.
