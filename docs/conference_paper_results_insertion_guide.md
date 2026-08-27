# ConflictLens Paper — Results Insertion Guide (v2)

This guide maps every Phase 4 experimental result to its exact insertion point in both
`docs/conference_paper_draft_v1.md` and `docs/ConflictLens_Conference_Paper_Draft_v1.docx`.

When Phase 4B experiments are complete, replace each placeholder with the verified value.
Do NOT insert guesses, synthetic values, or AI-annotated statistics as real-world results.

---

## 1. Abstract

| Placeholder | Paper Location | Data Source | Notes |
|---|---|---|---|
| `[FINAL EMPIRICAL RESULT SENTENCE TO BE INSERTED AFTER PHASE 4]` | Abstract, final sentence | Phase 4B evaluation output | Replace with: "Evaluated on a [N]-case benchmark, System D achieves X% correctness vs Y% for System A (p=Z, d=W)." |

---

## 2. Section V-A — Benchmark Composition (Table III in DOCX)

| Placeholder | Column | Source File | Notes |
|---|---|---|---|
| All `[TBD]` in Table III rows | REAL, CTRL, Dev, Test, Total | `data/benchmark/benchmark_v1/manifest.json` → `split_composition` | One entry per conflict type |
| `conflict_exists κ = [TBD]` | Prose below Table III | `experiments/calculate_agreement.py` output | After human adjudication completes |
| `conflict_type κ = [TBD]` | Prose below Table III | `experiments/calculate_agreement.py` output | |
| `expected_policy_action κ = [TBD]` | Prose below Table III | `experiments/calculate_agreement.py` output | |

---

## 3. Section V-B — End-to-End Performance (Table IV in DOCX)

All values require the held-out test set to be executed against Systems A, B, C, D
and evaluated by the LLM-as-a-Judge before insertion.

| Placeholder | System | Metric | Source |
|---|---|---|---|
| `[TBD]` — Factual Correctness | A, B, C, D | LLM Judge rubric 1 | `results/phase4/judge_output.jsonl` |
| `[TBD]` — Faithfulness | A, B, C, D | LLM Judge rubric 2 | `results/phase4/judge_output.jsonl` |
| `[TBD]` — Unsupported-Claim Rate | A, B, C, D | LLM Judge rubric 3 | `results/phase4/judge_output.jsonl` |
| `[TBD]` — Conflict Acknowledgment | A, B, C, D | LLM Judge rubric 4 | `results/phase4/judge_output.jsonl` |
| `[TBD]` — Abstention | A, B, C, D | LLM Judge rubric 5 | `results/phase4/judge_output.jsonl` |
| `p = [TBD]` | A vs. D primary | McNemar's test output | Holm-Bonferroni corrected |
| `effect size = [TBD]` | A vs. D primary | Cohen's d or odds ratio | Primary comparison |
| `95% CI = [TBD]` | A vs. D primary | Statistical test output | |

---

## 4. Section V-C — Adaptive Policy Behavior

| Placeholder | Location | Source |
|---|---|---|
| `κ = [TBD]` (human annotator agreement on policy action) | Paragraph below V-C heading | `experiments/calculate_agreement.py` after both annotators finish `annotator_1_validation.jsonl` + `annotator_2_validation.jsonl` |
| `[TBD]%` — policy accuracy | Same paragraph | System D predicted action vs. adjudicated expected action, test set |
| `[TBD]%` — System A unsupported rate on conflict cases | Same paragraph | LLM Judge rubric 3, filtered to conflict-type rows only |
| `[TBD]%` — System D unsupported rate on conflict cases | Same paragraph | As above for System D |
| `[TBD]%` — System D correct abstention rate | Same paragraph | System D ABSTAIN_OR_UNCERTAIN prediction on ABSTAIN ground-truth cases |

---

## 5. Section V-D — Efficiency and Cost (Table V in DOCX)

All values come from `result.latency_ms`, `result.input_tokens`, `result.output_tokens`,
`result.estimated_cost` fields in `ExperimentResultSchema` logged by `orchestrator_v2.py`.

| Placeholder | System | Metric | Aggregation |
|---|---|---|---|
| Mean Latency `[TBD]` | A, B, C, D | `latency_ms` | mean over test cases |
| Median Latency `[TBD]` | A, B, C, D | `latency_ms` | median |
| p95 Latency `[TBD]` | A, B, C, D | `latency_ms` | 95th percentile |
| Token count `[TBD]` | A, B, C, D | `total_tokens` | mean |
| Estimated cost `[TBD]` | A, B, C, D | `estimated_cost` | sum or mean per query |

---

## 6. Section V-E — Controlled Synthetic Validation

| Placeholder | Location | Notes |
|---|---|---|
| `[OPTIONAL SYNTHETIC VALIDATION — TO BE INSERTED]` | Section V-E paragraph | Insert ONLY if a controlled synthetic smoke test is run. Must be labeled "Synthetic Engineering Smoke Test" and must NOT be mixed into the real-world benchmark tables. Must include the disclaimer: "The synthetic evaluation is an engineering validation of pipeline behavior and is not used as evidence of real-world system performance." |

---

## 7. Figures Not Yet Generated (Result-Dependent)

| Figure | When to Generate | Data Source |
|---|---|---|
| Fig. 3 — Scalability curve (Blocking vs. Naive NLI calls) | After `run_research_validation.py` scalability output | `blocking_stats` in experiment logs |
| Fig. 4 — Answer quality bar chart (Systems A-D) | After Table IV is complete | LLM Judge output |
| Fig. 5 — Latency/cost scatter | After Table V is complete | Telemetry logs |

---

## 8. Paper Completion Checklist

### Human Annotation
- [ ] Two annotators complete `annotator_1_validation.jsonl` and `annotator_2_validation.jsonl` (50 cases each)
- [ ] Run `experiments/calculate_agreement.py` — obtain kappa for conflict_exists, conflict_type, expected_policy_action, severity
- [ ] Complete adjudication (`adjudication_validation.jsonl`)
- [ ] Seal benchmark (`manifest.json`) — record final case counts by type, REAL/CONTROLLED split, Dev/Test counts

### Phase 4B Execution
- [ ] Calibrate `tau_severity` and `tau_trust` on 75-case Dev set → freeze `config/thresholds.json`
- [ ] Execute Systems A, B, C, D on 300-case held-out Test set
- [ ] Run LLM-as-a-Judge evaluation on all four system outputs
- [ ] Run 60-case (20%) stratified human validation of Judge grades
- [ ] Run McNemar's and Wilcoxon tests → record p-values, effect sizes, CIs (Holm-Bonferroni)
- [ ] Compute policy accuracy (System D vs. adjudicated expected actions)

### Tables
- [ ] Fill Table III (Benchmark Composition) from manifest.json
- [ ] Fill Table IV (End-to-End Performance) from LLM Judge output
- [ ] Fill Table V (Latency/Cost) from telemetry logs

### Figures
- [ ] Generate Figure 3 (Scalability curve) if scalability experiment run
- [ ] Generate Figure 4 (Answer quality comparison) from Table IV
- [ ] Generate Figure 5 (Latency/cost) from Table V

### Abstract
- [ ] Replace `[FINAL EMPIRICAL RESULT SENTENCE TO BE INSERTED AFTER PHASE 4]` with actual A vs. D result

### Final Review
- [ ] Regenerate DOCX: `python experiments/build_paper_docx.py`
- [ ] Verify DOCX page count ≤ 6 pages in Microsoft Word
- [ ] Confirm no synthetic values appear in real-world results tables
- [ ] Confirm all kappa values are human-annotated, not AI-annotated
- [ ] Confirm no fabricated statistical values remain as real claims
