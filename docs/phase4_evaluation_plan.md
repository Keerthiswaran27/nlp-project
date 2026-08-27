# Phase 4: Research Evaluation & Experimental Results Plan

**Status**: Planning Phase (DO NOT EXECUTE)

Phase 1 (Foundation), Phase 2 (Conflict Engine), and Phase 3 (Adaptive RAG) are strictly **VERIFIED AND FROZEN**. Phase 4 focuses entirely on rigorous, reproducible experimental evaluation of the ConflictLens system against the Standard RAG baseline.

> [!IMPORTANT]  
> The objective is to produce defensible experimental evidence for the ConflictLens conference paper. We will evaluate statistical significance, human agreement, cost, scalability, and specific ablation hypotheses without modifying prior architectural pipelines.

---

## 1. Benchmark Provenance and Construction
We will use a **HYBRID** benchmark construction strategy. The benchmark prioritizes REAL, publicly obtainable evidence where practical, relying on controlled/synthetic cases only where natural examples are unobtainable.

*   **A. Real**: Naturally conflicting real-world/source evidence (e.g., Wikipedia edit histories, contradictory financial reports, conflicting news casualty counts).
*   **B. Controlled**: Constructed cases designed to guarantee specific conflict topologies.

Every case must have an explicit `REAL` or `CONTROLLED` label. We do not claim that the entire benchmark represents naturally occurring conflicts. If a conflict type has insufficient naturally occurring REAL cases (e.g., Semantic conflicts), this will be stated explicitly as a limitation, and the controlled component will be larger. Controlled cases will never be artificially relabeled as REAL. 

Results will be reported overall, and separately for REAL-only and CONTROLLED-only cases where sample size permits.

### Benchmark Structure
Each case will contain, where applicable: `case_id`, `query`, `domain`, `source_documents`, `retrieved_chunks`, `ground_truth_facts`, `conflict_type`, `conflict_existence`, `severity`, `evidence_correctness`, `expected_policy_action`, `provenance`, and `real_controlled_tag`. Missing reliable annotations will be marked `UNKNOWN`.

### Benchmark Size & Power Claim
*   **Proposed Target**: 375 cases.
*   **Split**: 75 Development/Calibration (20%), 300 Held-out Test (80%)
*   **Test Set Composition (Target)**: 50 NO_CONFLICT, 50 NUMERICAL, 50 TEMPORAL, 50 VERSION, 50 AUTHORITY, 50 SEMANTIC.

*Power Claim*: 375 cases is the proposed minimum benchmark size, subject to formal power analysis for the primary paired comparison. Per-conflict-type analyses will be treated as secondary or exploratory unless adequately powered.
Formal power analysis assumptions that will dictate final sizing:
- **Primary comparison**: Standard RAG (System A) vs Full Adaptive Policy (System D) on factual correctness.
- **Expected effect size**: To be determined prior to final sizing (e.g., Cohen's d ~ 0.5 or Odds Ratio equivalent).
- **Alpha**: 0.05
- **Desired power**: 0.80
- **Paired outcome type**: Binary (McNemar) or Ordinal (Wilcoxon).
- **Multiple comparisons**: Bonferroni/Holm correction applied.
*(The benchmark size may be increased if the formal calculation requires it).*

---

## 2. Annotation Protocol
Every case will be evaluated by at least two independent annotators for fields that materially affect evaluation: `conflict_existence`, `conflict_type`, `severity`, `evidence_correctness` (where determinable), and `expected_policy_action`.

*   **Metrics**: Cohen's Kappa (categorical) and appropriate ordinal agreement (severity). Disagreements resolved via adjudication.
*   **Expected Policy Action**: Defined *independently* from system outputs using an evidence-grounded framework:
    *   NO_CONFLICT -> `NORMAL_ANSWER`
    *   LOW-SEVERITY conflict (resolvable) -> `NORMAL_ANSWER`
    *   HIGH-SEVERITY conflict + insufficiently trusted evidence -> `ADDITIONAL_RETRIEVAL`
    *   HIGH-SEVERITY conflict + credible sources genuinely disagree -> `PRESENT_CONFLICT`
    *   After additional retrieval, evidence still insufficient -> `ABSTAIN_OR_UNCERTAIN`

> [!CAUTION]  
> ConflictLens predictions will NEVER be used to create ground truth annotations.

---

## 3. Calibration Procedure
Using the `ThresholdCalibrator`, the Dev/Calibration set (75 cases) will be exclusively used to freeze parameters.
1.  Calibrate `tau_severity` and `tau_trust` on Dev annotations.
2.  Export `config/thresholds.json` containing dataset version, calibration method, selected thresholds, timestamp, and config version.
3.  **FREEZE** thresholds before Held-out test evaluation.

---

## 4. Experiment Matrix
We will execute Paired Evaluation—every system will process the exact same query, initial retrieved evidence, and generation parameters.

*   **A. Standard RAG**
*   **B. ConflictLens — No Adaptive Policy** (Isolates conflict intelligence/trust-aware handling)
*   **C. ConflictLens — Adaptive Policy, No Additional Retrieval** (Isolates adaptive policy contribution)
*   **D. ConflictLens — Full Adaptive Policy** (Isolates incremental value of additional retrieval)

---

## 5. Primary Metrics
1.  **Factual Correctness** (Exact Match/Normalized)
2.  **Evidence Faithfulness**
3.  **Unsupported-Claim Rate**
4.  **Conflict Acknowledgment Accuracy**
5.  **Appropriate Abstention/Uncertainty**
6.  **Policy Action Accuracy**
7.  **Telemetry** (Latency, Input/Output Tokens, Estimated API Cost)

*(ROUGE-L remains supplementary. Cost reduction claims will only be made if empirically demonstrated).*

---

## 6. Statistical Analysis
Tests will be selected according to the actual metric and paired-data characteristics:
*   **Binary paired outcomes**: McNemar's test where appropriate (e.g., Correctness, Faithfulness).
*   **Ordinal or continuous paired outcomes**: Wilcoxon signed-rank where distributional assumptions are not justified.
*   **Reporting**: We will report the effect size, confidence interval, and p-value alongside hypothesis tests. Multiple comparisons will be explicitly addressed (e.g., Holm-Bonferroni correction).

Latency and cost telemetry will additionally be summarized with Mean, Median, and p95 where appropriate.

---

## 7. LLM Judge Bias and Human Validation

### LLM-as-a-Judge Configuration
We will use a stronger independent model as the evaluator. The Judge will *never* receive system names ("ConflictLens") or the expected target action. Labels will be anonymized (`SYSTEM_A`, `SYSTEM_B`, etc.).
The Judge will output structured JSON across the 5 qualitative dimensions (Correctness, Faithfulness, Unsupported Claims, Conflict Acknowledgment, Appropriate Uncertainty) using strict independent rubrics for each.

### Judge Bias Check
Where feasible, we will randomize answer ordering, randomize system labels, and swap presentation order to verify whether the Judge's scores fluctuate based on identity/presentation.

### Human Validation
A stratified 20% subset (60 cases across NO_CONFLICT, conflict types, severities, systems, and policy actions) will be graded by 2 human annotators. Inter-annotator agreement and Human vs LLM agreement will be calculated. Disagreements will be adjudicated. LLM Judge outputs will *never* be referred to as ground truth.

---

## 8. Scalability & Cost/Latency Experiments

### Scalability (Blocking)
We will compare Naive All-Pairs vs. Canonical Blocking on controlled fact sets varying N, blocks, and size distribution. We will measure candidate comparisons, actual NLI calls, and runtime, entirely separated from answer-quality experiments.

### Cost & Latency
We will track retrieval, extraction, NLI, policy, generation, and total latencies alongside exact token counts and estimated API costs for systems A, B, C, D.

---

## 9. Planned Tables and Figures

### Tables
1.  **Table 1**: Benchmark composition
2.  **Table 2**: Conflict detection performance by type
3.  **Table 3**: Standard RAG vs ConflictLens answer quality
4.  **Table 4**: Ablation results
5.  **Table 5**: Policy selection performance
6.  **Table 6**: Latency/token/cost comparison

### Figures
1.  **Figure 1**: Final ConflictLens architecture
2.  **Figure 2**: Answer quality comparison
3.  **Figure 3**: Ablation comparison
4.  **Figure 4**: Blocking/scalability curve
5.  **Figure 5**: Latency/cost trade-off

---

## 10. FROZEN EXPERIMENTAL CONFIGURATION

The following parameters must remain explicitly fixed and marked as frozen **BEFORE** the held-out test set is executed:

*   **benchmark version**: (To be defined upon creation)
*   **case count**: 375 (subject to power analysis)
*   **REAL/CONTROLLED composition**: (To be tracked per query)
*   **Dev/Test split**: 20% Dev / 80% Test
*   **annotation protocol**: 2 independent + adjudicator
*   **generator model**: `gpt-4o-mini`
*   **generator parameters**: Temperature=0.0, Top_p=1.0, MaxTokens=500
*   **NLI model**: `cross-encoder/nli-deberta-v3-small`
*   **retrieval configuration**: Phase 1 vector similarity, top-K
*   **prompt versions**: Standard RAG vs Phase 3 dynamic prompts
*   **trust configuration**: Phase 2 Trust Estimator weights
*   **severity configuration**: Phase 2 Severity Estimator logic
*   **calibrated thresholds**: `tau_severity`, `tau_trust` (from Dev calibration)
*   **LLM judge configuration**: Model, temp, and anonymization strategy
*   **evaluation rubrics**: Definitions for the 5 qualitative metrics
*   **statistical procedures**: Pre-registered mapping (McNemar for binary, Wilcoxon for ordinal)

**Research Integrity Rule**: After freezing, we will NEVER modify the test set, methodology, or thresholds based on test results. Unexpected outcomes will be recorded rather than silently changed.
