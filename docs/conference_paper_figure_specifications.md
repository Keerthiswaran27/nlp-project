# ConflictLens Paper Figure Specifications

## Figure 1 — Main ConflictLens Architecture

| Field | Value |
|---|---|
| **Figure number** | 1 |
| **Filename** | `docs/paper_figures/figure1_architecture.jpg` |
| **Title** | ConflictLens Framework Architecture |
| **Purpose** | Primary architecture diagram showing the complete data flow from user query to final response |
| **Paper section** | Section III (Framework) — referenced as "Figure 1" |
| **Recommended size** | Full column width (~3.3 inches in IEEE two-column) |
| **Source** | Implementation-derived (all nodes reflect actual Phase 1/2/3 source code) |
| **Caption** | "Fig. 1. ConflictLens framework architecture. Retrieved evidence chunks flow through fact extraction, normalization, canonical blocking (bounding NLI calls to O(b²) within blocks), five conflict detectors, conflict graph clustering, and severity/trust estimation. The Adaptive Response Policy selects among four response strategies. ADDITIONAL_RETRIEVAL triggers a bounded second-round retrieval loop (K+1...2K) and re-analysis." |

**Components shown:**
- Phase 1: ChromaDB + SentenceTransformers retrieval
- Phase 2: Conflict Intelligence Engine (extraction, normalization, blocking, 5 detectors, graph, severity, trust)
- Phase 3: Adaptive Response Policy with tau_severity / tau_trust thresholds
- Four policy outputs: NORMAL_ANSWER, PRESENT_CONFLICT, ADDITIONAL_RETRIEVAL, ABSTAIN_OR_UNCERTAIN
- Second-round retrieval feedback loop

---

## Figure 2 — Adaptive Policy Decision Logic and Experimental Ablations

| Field | Value |
|---|---|
| **Figure number** | 2 |
| **Filename** | `docs/paper_figures/figure2_systems_policy.jpg` |
| **Title** | Adaptive Policy Decision Logic and Experimental Ablation Systems |
| **Purpose** | Left: deterministic flowchart of the AdaptiveResponsePolicy. Right: color-coded summary of the four ablated systems A–D |
| **Paper section** | Section III-E (Adaptive Policy) and Section IV-C (Experimental Systems) |
| **Recommended size** | Full page width spanning both columns |
| **Source** | Implementation-derived (policy.py and orchestrator_v2.py) |
| **Caption** | "Fig. 2. Left: Adaptive Response Policy decision logic. The policy evaluates max conflict severity and trust against calibrated thresholds tau_severity and tau_trust. System D executes bounded additional retrieval (K+1...2K) and re-analyzes on the second round. Right: Four ablation systems. Each system uses identical initial retrieved evidence and generation parameters to enable paired statistical testing." |

**Components shown:**
- Left: decision diamonds for tau_severity, highly-trusted-fact count, and tau_trust checks
- Left: all four policy outputs as leaf nodes
- Left: second-round loop annotation for System D
- Right: Systems A, B, C, D with color coding and one-line descriptions

---

## Figure 3 — (Supplementary) Blocking Scalability Curve

| Field | Value |
|---|---|
| **Figure number** | 3 (supplementary / result-dependent) |
| **Filename** | `docs/paper_figures/figure3_scalability_curve.png` (TO BE GENERATED) |
| **Title** | Canonical Blocking vs. Naive All-Pairs NLI Calls |
| **Purpose** | Line graph comparing O(n²) naive all-pairs NLI calls vs. canonical blocking NLI calls as a function of extracted fact count N |
| **Paper section** | Section V-C (Efficiency / RQ4) — only include if page budget allows |
| **Recommended size** | Single column width |
| **Source** | RESULT-DEPENDENT — requires Phase 4 scalability experiment output |
| **Data required** | From `experiments/run_research_validation.py` scalability instrumentation |
| **Caption** | "Fig. 3. NLI inference calls required by naive all-pairs comparison vs. canonical blocking as a function of extracted facts N. Blocking reduces quadratic call growth to O(b²) within blocks." |

---

## Placeholder Figures (Result-Dependent, Phase 4B)

The following figure specifications are prepared but must NOT be created until actual experimental values are available:

### Figure 4 — System A/B/C/D Answer Quality Comparison
- Bar chart comparing Factual Correctness, Faithfulness, Unsupported-Claim Rate, Conflict Acknowledgment, Abstention across A/B/C/D
- Data source: Table II (held-out test set LLM Judge grades)

### Figure 5 — Latency/Cost Trade-Off
- Scatter or bar plot of mean latency vs. estimated cost per query for A/B/C/D
- Data source: Table III telemetry

**DO NOT generate Figures 4 or 5 with fabricated values. Generate only after Phase 4B results are available.**
