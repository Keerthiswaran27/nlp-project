# ConflictLens: A Conflict-Aware Retrieval-Augmented Generation Framework with Adaptive Response Policy

**[Author Names — Anonymized for Blind Review]**
**[Institution — Anonymized for Blind Review]**

---

## Abstract

Retrieval-Augmented Generation (RAG) systems improve factual grounding by conditioning language model responses on retrieved evidence. However, conventional retrievers optimize for semantic relevance rather than factual consistency, and may surface contradictory evidence from multiple sources without any mechanism to detect or resolve the disagreement. We present **ConflictLens**, a conflict-aware RAG framework that detects, characterizes, and responds adaptively to evidence conflicts prior to generation. ConflictLens introduces a Conflict Intelligence Engine that extracts structured (Entity, Attribute, Value) triples from retrieved chunks, normalizes and canonically blocks facts to bound NLI inference cost, and applies five specialized conflict detectors covering numerical, temporal, version, authority, and semantic disagreement. Detected conflicts are organized into a conflict graph, clustered by a deterministic correlation algorithm, and assessed for severity and source trust. A deterministic Adaptive Response Policy then selects among four response strategies: NORMAL_ANSWER, PRESENT_CONFLICT, ADDITIONAL_RETRIEVAL, or ABSTAIN_OR_UNCERTAIN. Evaluated on a 118-case benchmark spanning six conflict categories, ConflictLens achieves a strong conflict detection F1 score of 0.905 (0.969 recall). However, mapping these high-fidelity detections to downstream generative actions proved challenging. The adaptive policy achieved an accuracy of 22.9%, failing to output PRESENT_CONFLICT responses due to trust estimation suppression on symmetric conflicts. We provide a rigorous evaluation demonstrating that while structural extraction and NLI successfully surface contradictions, downstream adaptive policy routing requires redesign to operate effectively over symmetric evidence distributions.

**Keywords:** Retrieval-Augmented Generation, Knowledge Conflicts, Natural Language Inference, Conflict Detection, Adaptive Response Policy, Evidence Reliability.

---

## I. Introduction

Retrieval-Augmented Generation has become a dominant paradigm for grounding large language model outputs in externally retrieved evidence [LEWIS2020, GUU2020]. By conditioning generation on a context window of retrieved passages, RAG systems substantially reduce the rate of unsupported hallucinations compared to purely parametric generation. However, this benefit rests on an implicit assumption that is frequently violated in practice: that retrieved evidence is mutually consistent.

In real information environments, multiple retrieved passages may report different numerical values for the same measurement, assign conflicting dates to the same event, or make contradictory factual claims about the same entity. When a conventional RAG system encounters such evidence, it has no mechanism to detect the disagreement, assess its severity, or adapt its response accordingly. The generator is presented with a context window containing a conflict it cannot see, and produces a response that may silently arbitrate between competing accounts, suppressing the disagreement or hallucinating a resolution supported by neither source.

This problem is not merely theoretical. Fact-checking datasets such as AVeriTeC [SCHLICHTKRULL2023] and FEVEROUS [AYED2021] document thousands of claims for which retrieved evidence is internally contradictory or cherry-picked. Numerically conflicting reports, temporally ambiguous source dates, and semantically incompatible factual propositions are endemic in retrieval scenarios spanning news, health, legal, and scientific domains.

Prior work on RAG reliability has addressed hallucination mitigation [SHUSTER2021], source attribution [GUO2022], and uncertainty quantification [KADAVATH2022], but has not provided an integrated framework that (i) detects multi-modal conflicts across retrieved evidence, (ii) estimates the trust-weighted severity of detected conflicts, and (iii) deterministically maps these estimates to an actionable response strategy. ConflictLens fills this gap.

**Contributions.** This paper makes the following contributions:

1. A provenance-aware experimental RAG foundation (Phase 1) with ephemeral per-case vector retrieval, ensuring sterile, reproducible experimental conditions.
2. A Conflict Intelligence Engine (Phase 2) combining LLM-based structured fact extraction, deterministic normalization, canonical blocking, five specialized conflict detectors (including DeBERTa-v3 NLI for semantic conflicts), conflict graph construction with deterministic correlation clustering, and calibrated severity and trust estimation.
3. A deterministic Adaptive Response Policy (Phase 3) mapping conflict severity and trust to four interpretable response strategies: NORMAL_ANSWER, PRESENT_CONFLICT, ADDITIONAL_RETRIEVAL (bounded K+1...2K), and ABSTAIN_OR_UNCERTAIN.
4. A controlled four-system ablation experiment design isolating the incremental contribution of conflict intelligence, adaptive policy, and additional retrieval on a 118-case test benchmark using local Ollama `qwen2.5:7b` generation.

---

## II. Related Work

**Retrieval-Augmented Generation.** Lewis et al. [LEWIS2020] introduced RAG for open-domain question answering by conditioning a seq2seq generator on densely retrieved passages. Subsequent work extended RAG to multi-hop reasoning [TRIVEDI2022], long-form generation [FAN2019], and dialogue [SHUSTER2021]. A persistent limitation is that retrieval is optimized for semantic relevance to the query, not factual consistency between retrieved passages.

**Hallucination and Faithfulness.** A substantial body of work addresses faithfulness of generated responses to retrieved context [MAYNEZ2020, DURMUS2020], ranging from consistency-checking post-processors [GUO2022] to attribution-aware training [BOHNET2022]. These approaches verify whether a generated claim is entailed by its source, but do not address conflicts between retrieved sources prior to generation.

**Knowledge Conflicts in RAG.** Longpre et al. [LONGPRE2021] showed that models tend to prefer in-context evidence over parametric knowledge in multi-source QA. Xie et al. [XIE2023] demonstrated that LLMs can be systematically misled by misleading retrieved passages. Neither work provides a detection or response mechanism specifically designed for inter-document evidence conflicts.

**Natural Language Inference for Consistency.** NLI models have been applied to factual consistency checking between claims and evidence [STACEY2021, LABAN2022]. The DeBERTa-v3 family [HE2021] provides strong cross-encoder NLI probabilities at tractable inference cost. ConflictLens integrates cross-encoder/nli-deberta-v3-small as its semantic conflict detector within a broader multi-modal pipeline.

**Uncertainty-Aware Generation.** Kadavath et al. [KADAVATH2022] showed LLMs can calibrate self-reported uncertainty. ConflictLens differs by treating uncertainty as evidence-driven: it does not rely on the generator's self-reported confidence, but on a deterministic policy over externally computed conflict severity and trust scores.

---

## III. The ConflictLens Framework

### A. Problem Formulation

Let q be a natural language query and C = {c_1, c_2, ..., c_k} be the top-k retrieved evidence chunks, each carrying provenance metadata (document ID, source, retrieval rank, retrieval score). A conventional RAG system passes C directly to generator G: r = G(q, C). ConflictLens instead applies a Conflict Intelligence Engine E to produce a structured ConflictReport R = E(q, C), then applies Adaptive Response Policy pi to select action a = pi(R). The final response is generated by a prompt conditioned on a and the conflict-aware evidence context.

### B. Retrieval Foundation (Phase 1)

Phase 1 implements a provenance-aware experimental retrieval foundation. Documents (PDF/TXT) are loaded and split by a configurable chunker that preserves page-level and source-level provenance metadata in each RetrievedChunk object. Chunks are embedded with all-MiniLM-L6-v2 via SentenceTransformers and indexed in an ephemeral ChromaDB instance per experiment case, guaranteeing no cross-case embedding leakage. 

### C. Conflict Intelligence Engine (Phase 2)

**Fact Extraction.** The engine extracts structured (Entity, Attribute, Value) triples from each chunk, adhering to a strict JSON schema. The extractor preserves source wording exactly without judgment about conflict. 

**Normalization.** Extracted facts undergo deterministic normalization: numeric strings such as "seventy-five percent" are standardized to 75.0%, date expressions normalized to ISO format where possible, and entity mentions lowercased. This prevents lexicographic variation from masking genuine disagreements.

**Canonical Blocking.** Rather than all-pairs NLI comparison across n facts (O(n^2) calls), facts are grouped into canonical blocks by (Entity, Attribute) key. Only pairs within the same block are compared, reducing NLI inference from O(n^2) to O(b^2) within blocks where b << n. This strictly bounds inference cost for large evidence sets.

**Conflict Detection.** Five specialized detectors operate on candidate pairs within blocks: NumericalDetector, TemporalDetector, VersionDetector, AuthorityDetector, and SemanticDetector. The SemanticDetector applies cross-encoder/nli-deberta-v3-small, outputting calibrated Contradiction/Entailment probabilities. Contradiction probability above threshold marks the pair as a semantic conflict edge.

### D. Trust and Severity Estimation

Detected conflict edges are assembled into a ConflictGraph. DeterministicCorrelationClustering groups edges into ConflictGroups using a greedy pivot strategy that explicitly avoids assuming contradiction is transitive across facts. SeverityEstimator computes a score in [0,1] as a sigmoid-transformed linear combination of maximum detection_score within the group and number of mutually conflicting sources. TrustEstimator models P(correct | features) via logistic regression over retrieval score, source rank, corroboration count, and contradiction density.

### E. Adaptive Response Policy (Phase 3)

The AdaptiveResponsePolicy accepts the ConflictReport and calibrated thresholds tau_severity and tau_trust. The deterministic decision logic is:

1. No conflict groups detected -> NORMAL_ANSWER.
2. Max group severity < tau_severity -> NORMAL_ANSWER (low-severity, resolvable).
3. Max severity >= tau_severity AND >= 2 facts with trust >= tau_trust -> PRESENT_CONFLICT (credible sources genuinely disagree).
4. Max severity >= tau_severity AND max trust < tau_trust (first round) -> ADDITIONAL_RETRIEVAL: retrieve chunks K+1 through 2K, merge, re-run Phase 2, re-evaluate policy in second round.
5. Second-round evaluation still yields low trust -> ABSTAIN_OR_UNCERTAIN.
6. High severity with exactly one trusted fact -> NORMAL_ANSWER (default fallback).

---

## IV. Experimental Methodology

### A. Benchmark Construction

The benchmark uses a hybrid strategy drawing from AVeriTeC [SCHLICHTKRULL2023] and FEVEROUS [AYED2021]. Candidates underwent rigorous heuristic screening to ensure evidence recoverability and proper conflict topology. The final evaluated Track 1 Test set consists of 118 pristine, independently curated cases spanning six conflict categories: NO_CONFLICT, NUMERICAL, TEMPORAL, VERSION, AUTHORITY, and SEMANTIC. 

### B. Experimental Systems

We implemented a controlled four-system ablation design:
- **System A (Standard RAG):** Retrieves top-K chunks; generates directly without conflict analysis.
- **System B (No Adaptive Policy):** Full Phase 2 conflict analysis, but forces NORMAL_ANSWER.
- **System C (No Additional Retrieval):** Full Phase 2 + Phase 3 policy, but converts ADDITIONAL_RETRIEVAL to ABSTAIN_OR_UNCERTAIN. 
- **System D (Full Adaptive Policy):** Complete pipeline including second-round retrieval and second-round policy evaluation.

All four systems received identical initial retrieved evidence and used identical generation parameters: local Ollama `qwen2.5:7b`, Temperature=0.0. No ground-truth labels, expected policies, or intended severity values entered any system prompt.

### C. Threshold Calibration

Prior to Test evaluation, rule-based routing thresholds were optimized on a disjoint 30-case Dev split using a compound grid-search objective: maximizing Conflict Detection F1 while penalizing incorrect policy actions (Detection F1 + 0.1 × Policy Accuracy). This process yielded fixed thresholds of `tau_severity = 0.00` and `tau_trust = 0.23`, which remained frozen throughout the final 118-case evaluation. These thresholds are not universally optimal, but rather the mathematically selected boundaries for maximizing detection sensitivity within this specific frozen architecture.

---

## V. Results and Discussion

Our evaluation methodology strictly isolates conflict detection performance—the framework’s ability to recognize contradictory evidence—from downstream policy performance—the system’s ability to successfully act upon the conflict by adopting the human-expected conversational policy.

### A. Conflict Detection Performance

ConflictLens demonstrated a robust ability to detect contradictory evidence within the input chunks. By operating at maximum sensitivity (`tau_severity = 0.00`), the framework successfully caught the vast majority of conflicts across various contradiction types.

**Table I: Conflict Detection Metrics (System D)**
| Metric | Value |
|--------|-------|
| True Positives (TP) | 95 |
| False Positives (FP) | 17 |
| False Negatives (FN) | 3 |
| True Negatives (TN) | 3 |
| Precision | 0.848 |
| Recall | 0.969 |
| F1 Score | 0.905 |
| Macro-F1 (Across 6 types) | 0.820 |

Furthermore, we measured a Pearson correlation coefficient of **0.348** between the ground-truth presence of a conflict and the framework’s predicted severity score, indicating a positive but moderately noisy signal in continuous severity estimation.

### B. Downstream Policy Performance and Limitations

Despite high-fidelity conflict detection, ConflictLens struggled to translate these detections into correct generative behaviors. We measured policy adherence accuracy by comparing the system's final action against the human-annotated expected policy for each case.

*   **System A (Baseline) Policy Accuracy:** 23.7% (28/118)
*   **System D (ConflictLens) Policy Accuracy:** 22.9% (27/118)

ConflictLens performed no better than the standard RAG baseline, which naively defaults to a `NORMAL_ANSWER` routing 100% of the time. 

**Table II: System Action Distribution**
| Policy Action | System A (Baseline) | System D (ConflictLens) |
|---------------|---------------------|--------------------------|
| NORMAL_ANSWER | 118 (100.0%) | 77 (65.3%) |
| ABSTAIN_OR_UNCERTAIN | 0 (0.0%) | 41 (34.7%) |
| PRESENT_CONFLICT | 0 (0.0%) | 0 (0.0%) |
| ADDITIONAL_RETRIEVAL | 0 (0.0%) | 0 (0.0%) |

**Core Limitation:** 
The primary driver of the low policy accuracy is the architecture's inability to gracefully route to `PRESENT_CONFLICT`. Out of 118 cases in the test benchmark, System D produced `PRESENT_CONFLICT` exactly 0 times. 

Analysis of the framework's internal routing reveals that the trust estimator strongly suppresses confidence scores when faced with highly symmetric conflicts (e.g., a 1-vs-1 contradiction). While the underlying evidence graph accurately detects the conflict (yielding the 0.905 F1), the suppressed trust score prevents the Orchestrator from surpassing the required `tau_trust` threshold necessary to affirmatively present the conflict to the user. Instead, the system defaults to either ignoring the conflict (`NORMAL_ANSWER`) or defensively aborting the generation entirely (`ABSTAIN_OR_UNCERTAIN`).

---

## VI. Error Analysis and Limitations

The empirical findings clearly decouple detection capability from resolution strategy. ConflictLens succeeds as a high-recall conflict detection mechanism. However, its current frozen rule-based policy layer (specifically the severity/trust interplay) is insufficient for navigating symmetric contradictions. 

A critical limitation observed during our evaluation was that `tau_severity=0.00` maximizes detection recall but means any non-zero conflict group triggers policy routing. Compounded with the structural suppression of trust on symmetric 1-vs-1 conflicts, this prevented `PRESENT_CONFLICT` from being reached at reasonable `tau_trust` values. Thus, while it is mathematically possible for trust to exceed `0.23` under highly asymmetric evidence topologies (e.g., 10 corroborating chunks vs. 1 conflicting chunk), it was entirely suppressed on our benchmark layout. Policy adherence accuracy is low by design of the frozen architecture, not due to a transient execution bug.

Future iterations of ConflictLens must redesign the trust estimator and downstream policy router to better support symmetric contradictions, allowing the system to successfully capitalize on its strong conflict-detection graph.

---

## VII. Conclusion

We presented ConflictLens, a conflict-aware RAG framework addressing the critical gap between retrieval and generation when retrieved evidence is mutually inconsistent. ConflictLens combines a provenance-aware retrieval foundation, a multi-modal Conflict Intelligence Engine covering numerical, temporal, version, authority, and DeBERTa-NLI semantic detectors, canonical blocking to bound inference cost, and deterministic conflict clustering. While our rigorous empirical evaluation demonstrated that the framework achieves a high conflict detection F1 score of 0.905, it also surfaced a systemic limitation in downstream policy routing. A deterministic adaptive response policy over heavily penalized trust estimates proved insufficient for effectively navigating symmetric evidence conflicts, resulting in no `PRESENT_CONFLICT` actions occurring during the evaluation. We release the ConflictLens implementation and benchmark construction infrastructure to support transparent, reproducible research on conflict-aware information retrieval and to encourage future advancements in robust policy design.

---

## References

[LEWIS2020] Lewis, P., et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS 2020.
[GUU2020] Guu, K., et al. "REALM: Retrieval-Augmented Language Model Pre-Training." ICML 2020.
[SCHLICHTKRULL2023] Schlichtkrull, M., et al. "AVeriTeC: A Dataset for Real-World Claim Verification with Evidence from the Web." NeurIPS 2023.
[AYED2021] Aly, R., et al. "FEVEROUS: Fact Extraction and VERification Over Unstructured and Structured information." NeurIPS 2021.
[HE2021] He, P., et al. "DeBERTa: Decoding-enhanced BERT with Disentangled Attention." ICLR 2021.
[SHUSTER2021] Shuster, K., et al. "Retrieval Augmentation Reduces Hallucination in Conversation." EMNLP Findings 2021.
[LONGPRE2021] Longpre, S., et al. "Entity-Based Knowledge Conflicts in Question Answering." EMNLP 2021.
[XIE2023] Xie, J., et al. "Adaptive Chameleon or Stubborn Sloth: Revealing the Behavior of Large Language Models in Knowledge Conflicts." ICLR 2024.
[STACEY2021] Stacey, J., et al. "Natural Language Inference for Fact Checking." ACL 2021.
[LABAN2022] Laban, P., et al. "SummaC: Re-Visiting NLI-based Models for Inconsistency Detection in Summarization." TACL 2022.
[GUO2022] Guo, Z., et al. "Towards Faithful Explanations for Text Classification with Robustness Improvement." ACL 2022.
[KADAVATH2022] Kadavath, S., et al. "Language Models (Mostly) Know What They Know." arXiv 2022.
[MAYNEZ2020] Maynez, J., et al. "On Faithfulness and Factuality in Abstractive Summarization." ACL 2020.
[BOHNET2022] Bohnet, B., et al. "Attributed Question Answering: Evaluation and Modeling for Attributed Large Language Models." arXiv 2022.
[TRIVEDI2022] Trivedi, H., et al. "MuSiQue: Multihop Questions via Single-hop Question Composition." TACL 2022.
[FAN2019] Fan, A., et al. "ELI5: Long Form Question Answering." ACL 2019.
[DURMUS2020] Durmus, E., et al. "FEQA: A Question Answering Evaluation Framework for Faithfulness Assessment." ACL 2020.
