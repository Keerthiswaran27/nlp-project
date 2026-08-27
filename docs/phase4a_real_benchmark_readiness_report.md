# Phase 4A Real-World Benchmark Readiness Report

**Generated:** 2026-08-25  
**Status:** BENCHMARK NOT SEALED — HUMAN VALIDATION PENDING  
**Analyst:** AI audit pass (evidence-grounded signals only)

---

## 1. Current Candidate Pool

| Item | Count |
|---|---|
| Originally mined candidates | 1,000 |
| FEVEROUS candidates (rejected at screening) | 500 |
| AVeriTeC candidates retained after screening | 350 |
| Candidates in `human_review_queue.jsonl` | 350 |
| AI preliminary annotations completed | 350 |
| Human annotations completed | **0** |
| Final benchmark cases | **0** |

---

## 2. Data Sources

| Dataset | Records processed | Candidates | Outcome |
|---|---|---|---|
| AVeriTeC | 500 | 500 | 350 survived screening |
| FEVEROUS | 500 | 500 | **All 500 rejected** |

**FEVEROUS rejection reason:** FEVEROUS `baseline_output` JSONL files contain only Wikipedia element identifiers (e.g., `Algebraic_logic_sentence_0`). The actual evidence text is stored in an external SQLite database that was not downloaded. Evidence that cannot be independently recovered and read by a human annotator is ineligible per the project's strict inclusion criteria. This is a hard technical blocker, not a quality judgment.

---

## 3. Evidence Availability (AVeriTeC 350-case pool)

| Signal | Count |
|---|---|
| Provenance status = AVAILABLE | **350 / 350** (100%) |
| Evidence completeness = COMPLETE (schema flag) | **350 / 350** (100%) |
| ev_B ≥ 15 words (substantive second piece of evidence) | **207 / 350** (59%) |
| ev_B 5–14 words (marginal) | 62 / 350 (18%) |
| ev_B < 5 words (insufficient for conflict determination) | **81 / 350** (23%) |

The 81 candidates with Evidence B < 5 words are effectively unreviewable. These are the AVeriTeC "single-word answer" cases (`"Yes"`, `"No"`, `"True"`) identified in the AI preliminary pilot. They must be excluded from any defensible benchmark regardless of human annotation.

---

## 4. Provenance Quality

All 350 AVeriTeC candidates carry at least one source URL. The top-scoring candidates carry 2–7 independent URLs pointing to archived web pages, parliamentary records, government publications, and news sources. URL-level provenance is structurally available for all 350, though individual URL liveness was not verified in this audit pass.

---

## 5. REAL vs CONTROLLED Assessment

**Critical finding:** After deeply inspecting the top-quality candidates (scores 13–15), a structural problem emerges.

The AVeriTeC evidence pairs do NOT represent two independent retrieved documents that organically conflict. Instead, AVeriTeC is a fact-checking dataset structured as:
- **Claim (query):** A potentially false statement
- **Evidence A, B, ...:** Web-retrieved evidence assembled by fact-checkers to evaluate the claim

In the majority of high-scoring cases:
- Evidence A and Evidence B are often about **different sub-aspects** of the claim, not two sources independently asserting conflicting values about the same property.
- The source dataset label (`Refuted`, `Supported`, `Conflicting Evidence`) reflects the **fact-checker's verdict about the claim**, not the presence of inter-document conflict between the evidence items themselves.
- For example: `AV_local_74` — Evidence A is about the Farm Bureau's history; Evidence B is about Joni Ernst's Senate career. These are not conflicting with each other.
- For example: `AV_local_71` — Evidence A reports a 12.4% decline in India-China trade (Jan-Feb 2020); Evidence B reports a 24.7% decline (7-month 2020 period). These cover **different time windows** and cannot be directly compared — this is a potential NUMERICAL conflict but requires human judgment to verify entity/attribute alignment.

**Assessment:**
- **Automatic REAL labeling is NOT scientifically defensible** for any of the 350 candidates.
- The source dataset label (`Refuted`, `Conflicting Evidence`, etc.) is categorically NOT equivalent to `case_type = REAL` in the ConflictLens sense. Using it as such would violate the project's research-integrity rule.
- The numerical conflict signal (109 candidates) and temporal signal (8 candidates) from regex patterns are **screening signals only**, not ground truth.

Every candidate must be labeled:

```
case_type = NEEDS_HUMAN_VERIFICATION
```

until a human (or a carefully supervised process) verifies that:
1. Evidence A and Evidence B concern the **same underlying entity/attribute/fact**.
2. The sources **genuinely contradict** each other, not merely discuss different aspects.
3. The conflict type is determinable from the text alone.

---

## 6. Conflict-Type Distribution (AI Preliminary, NOT Ground Truth)

These numbers come from `ai_full_annotations.jsonl` (annotation_source = AI_PRELIMINARY_REVIEW). They are **not validated.**

| Conflict Type | AI-predicted count | Note |
|---|---|---|
| NO_CONFLICT | 95 | AI's prediction only |
| NUMERICAL | 15 | AI's prediction only |
| TEMPORAL | 32 | AI's prediction only |
| VERSION | 0 | AI's prediction only |
| AUTHORITY | 28 | AI's prediction only |
| SEMANTIC | 25 | AI's prediction only |
| NOT_APPLICABLE (UNCERTAIN) | 155 | AI's prediction only |

The 155 UNCERTAIN cases include the 81 ev_B < 5 word cases plus additional cases where even the AI could not determine the conflict axis. These cannot enter the benchmark.

---

## 7. AI Annotation Role

The AI annotation (`ai_full_annotations.jsonl`) is:
- A **prioritization and screening signal**
- **NOT ground truth**
- **NOT human-validated**
- **NOT a substitute for Cohen's κ**

Its legitimate use in the current phase is:
- To rank candidates by predicted conflict type for human review queuing
- To identify cases where even the AI flags UNCERTAIN (automatically deprioritize)
- To select a stratified human validation subset (already done: 50-case `human_validation_queue.jsonl`)

---

## 8. Human Validation Requirement

**Is a defensible REAL benchmark achievable without any human annotation?**

**Answer: NO.**

Specifically:

- The evidence pairs cannot be automatically labeled REAL vs. CONTROLLED because AVeriTeC's structure does not guarantee inter-document conflict — it guarantees claim-level evidence retrieval.
- The REAL/CONTROLLED distinction requires a human to read Evidence A and Evidence B and confirm: "Yes, both concern the same attribute of the same entity and they genuinely contradict each other."
- The conflict taxonomy (NUMERICAL/TEMPORAL/SEMANTIC etc.) requires the same human judgment.
- Assigning ConflictLens ground-truth labels from source-dataset labels (`Refuted`) without reading the evidence would fabricate annotations.

**What is the minimum defensible human-verification workload?**

The answer depends on the claim we want to make in the paper:

| Target | Required human workload | Claim defensible |
|---|---|---|
| Zero verification — use AI labels as-is | 0 human hours | ❌ NOT defensible as ground truth |
| Engineering smoke-test only (not paper benchmark) | Read 10–20 cases yourself | ✅ Valid as "controlled synthetic/pilot verification" |
| Minimal pilot benchmark for paper (50 defensible cases) | Read ~80–100 cases (to yield ~50 confirmed REAL cases after rejection) | ✅ Defensible with honest disclosure |
| Target benchmark (375 cases) | Read ~500 cases (allowing for rejections) | Requires annotator(s) |

**Recommendation for minimum-viable pilot:**

A **10–20 case manually verified subset** can serve as a legitimate **"ConflictLens Engineering Pilot Benchmark"** with the following claims:
- Pipeline behavior verified on manually confirmed conflict/no-conflict cases
- NOT presented as a statistically powered benchmark
- NOT used to claim accuracy improvements
- Explicitly documented as a quality-validation pilot

---

## 9. Minimum Defensible Benchmark Size (Evidence-Based)

From the evidence quality audit:

| Tier | Score | Count | Suitability |
|---|---|---|---|
| Tier 1 | ≥ 10 | 143 | Strong candidate pool for human review |
| Tier 2 | 7–9 | 102 | Acceptable with human confirmation |
| Tier 3 | 5–6 | 83 | Borderline — skip unless quota needed |
| Weak | < 5 | 22 | Exclude |
| ev_B < 5 words | — | 81 | Exclude regardless of score |

**Defensible pool for human review:** Approximately 143 Tier-1 candidates (after removing the 81 ev_B < 5 word cases from the eligible set).

**Realistic yield:** Based on the AI pilot, approximately 40–50% of reviewed Tier-1 candidates are expected to confirm as genuine REAL conflicts after human review. This gives an expected yield of **57–72 confirmed REAL cases** from Tier-1 review.

A **50-case verified pilot benchmark** is feasible from Tier-1 review of ~100 candidates. This is sufficient for:
- Valid ablation comparisons (Systems A vs. D)
- Conflict-type sub-analyses (exploratory only, not powered)
- Proof-of-concept claims with honest statistical power disclosure

---

## 10. Dev / Test Feasibility

With 50 verified cases, a 15/35 Dev/Test split is feasible:
- **15 Dev cases** (threshold calibration for τ_severity and τ_trust)
- **35 Test cases** (held-out evaluation)

This is underpowered relative to the original 75/300 target. All statistical claims would need to acknowledge reduced power. Per-type analyses would be exploratory only.

With 100 verified cases (extending to Tier-2 review), a 25/75 Dev/Test split becomes available, improving but still underpowered for the original planned analysis.

---

## 11. Power Analysis

Using the frozen Phase 4 statistical plan (McNemar's test for binary paired outcomes, α = 0.05, desired power = 0.80):

| Scenario | Available N (Test) | Required N (McNemar, OR≈2.0) | Power at Available N | Conclusion |
|---|---|---|---|---|
| 50-case pilot (35 Test) | 35 | ~75–100 | ~0.50 | **Underpowered** |
| 100-case pilot (75 Test) | 75 | ~75–100 | ~0.75–0.80 | **Borderline** |
| 375-case target (300 Test) | 300 | ~75–100 | **>0.99** | Adequately powered |

**Honest conclusion:** A 50-case pilot benchmark is **NOT adequately powered** for primary RQ1 statistical claims (p-values and CIs would be approximate and wide). It IS adequate for:
- Proof-of-concept pipeline validation
- Qualitative conflict detection behavior demonstration
- Engineering validation of policy action selection

A 100-case verified benchmark (75 Test) reaches borderline adequacy for a McNemar test if the true odds ratio is ≥ 2.0. This is the **minimum defensible benchmark for any statistical claims in the paper.**

---

## 12. Leakage Validation

The Dev/Test split has not been applied yet (manifest shows `case_count = 0`). When applied:
- Split must be performed by random seed recorded in `manifest.json`
- τ_severity and τ_trust must be calibrated ONLY on Dev set
- No test-set cases may be inspected before thresholds are frozen

Current `dev_unannotated.jsonl` and `test_unannotated.jsonl` files are placeholder shells (122 and 124 bytes respectively — confirmed essentially empty). They cannot be used yet.

---

## 13. Schema Validation

The existing Phase 4A benchmark schema (`annotation_template.json`, `manifest.json`) is correctly structured. The `case_count = 0` in manifest accurately reflects the unsealed state. No leakage risk exists because no test cases have been evaluated.

---

## 14. Remaining Blockers

The following must be resolved before the benchmark can be sealed:

| Blocker | Severity | Resolution |
|---|---|---|
| **Zero human annotations** | 🔴 CRITICAL | At minimum, 1 human must read and label ~100 Tier-1 candidates to yield ~50 defensible cases |
| **REAL/CONTROLLED labels absent** | 🔴 CRITICAL | Cannot be assigned automatically — requires human reading of Evidence A vs B |
| **Conflict taxonomy unverified** | 🔴 CRITICAL | AI annotations are screening signals, not ground truth |
| **ev_B < 5 word cases** | 🟡 MEDIUM | These 81 cases must be excluded regardless of other decisions |
| **FEVEROUS excluded permanently** | 🟡 MEDIUM | Structural — requires full SQLite database to recover |
| **Benchmark underpowered at current size** | 🟡 MEDIUM | Disclose honestly in paper; plan Tier-2 expansion if time allows |
| **τ_severity, τ_trust uncalibrated** | 🟠 BLOCKED | Cannot calibrate until Dev set exists |
| **Test set execution** | 🟠 BLOCKED | Cannot run until benchmark is sealed |

---

## 15. Exact Next Action

The audit establishes that **the path forward requires a choice**:

### Option A — Minimal Engineering Pilot (Immediate, ~2–4 hours of human reading)
Read 15–20 of the highest-scoring Tier-1 candidates yourself. For each, determine:
1. Do Evidence A and B concern the same underlying fact/entity/attribute?
2. Do they genuinely contradict each other?
3. What is the conflict type (or NO_CONFLICT)?

This produces a **10–15 case verified pilot benchmark**, which is sufficient for:
- Proving the pipeline executes correctly end-to-end
- Demonstrating representative conflict detection behavior
- Engineering validation section in the paper
- **NOT** sufficient for statistical RQ1 claims

### Option B — Structured Annotation Sprint (1–2 days, yields 50–100 verified cases)
Use the `human_validation_queue.jsonl` (50 cases) with the `annotate_candidates.py` CLI tool. Two independent annotators (or one annotator with adjudication) complete the queue. This yields a borderline-powered 35–75 test-case benchmark suitable for exploratory statistical claims with honest power disclosure.

### Option C — Defer Real Benchmark, Use Synthetic Controlled Set for Paper
Construct a controlled synthetic benchmark (20–30 cases per conflict type, manually constructed with guaranteed conflict properties) as the primary evaluation vehicle. Report this as a "Controlled Engineering Evaluation" rather than a real-world benchmark. The real-world AVeriTeC-derived benchmark becomes future work. This is the fastest path to paper completion but requires honestly labeling it as controlled/synthetic.

**The agent recommends you review this report and explicitly choose Option A, B, or C before the next implementation step begins.**

---

*This report was produced by evidence-grounded audit only. No human annotations were fabricated. No AI labels were converted to ground truth. No benchmark statistics were invented.*
