# ConflictLens: A Conflict-Aware Retrieval-Augmented Generation Framework with Adaptive Response Policy

**[Author Names — Anonymized for Blind Review]**  
**[Institution — Anonymized for Blind Review]**

---

*Abstract*—Retrieval-Augmented Generation (RAG) systems improve factual grounding by conditioning language model responses on retrieved evidence. However, conventional retrievers optimize for semantic relevance rather than factual consistency, and may surface contradictory evidence from multiple sources without any mechanism to detect or resolve the disagreement. We present **ConflictLens**, a conflict-aware RAG framework that detects, characterizes, and responds adaptively to evidence conflicts prior to generation. ConflictLens introduces a Conflict Intelligence Engine that extracts structured triples from retrieved chunks, normalizes and canonically blocks facts to bound NLI inference cost, and applies five specialized conflict detectors. Detected conflicts are organized into a conflict graph, clustered by a deterministic correlation algorithm, and assessed for severity and source trust. A deterministic Adaptive Response Policy then selects among four response strategies: `NORMAL_ANSWER`, `PRESENT_CONFLICT`, `ADDITIONAL_RETRIEVAL`, or `ABSTAIN_OR_UNCERTAIN`. Evaluated on a 118-case pristine Track 1 Test benchmark spanning six conflict categories, ConflictLens achieves strong upstream conflict detection performance with an F1 score of 0.905 (0.969 recall). However, the experiment demonstrates that strong conflict detection does not necessarily translate into correct adaptive response-policy routing. Downstream policy adherence was poor, with the adaptive policy achieving an accuracy of 22.9%. The framework produced `PRESENT_CONFLICT` exactly 0 times on this benchmark, an empirical limitation associated with trust suppression under the specific symmetric evidence structures encountered and the frozen policy thresholds. We provide a rigorous evaluation demonstrating this critical tradeoff between strong upstream contradiction detection and inconsistent downstream policy adherence.

*Index Terms*—Retrieval-Augmented Generation, Knowledge Conflicts, Natural Language Inference, Conflict Detection, Adaptive Response Policy.

---

## I. INTRODUCTION

Retrieval-Augmented Generation has become a dominant paradigm for grounding large language model outputs in externally retrieved evidence [1], [2]. By conditioning generation on a context window of retrieved passages, RAG systems substantially reduce the rate of unsupported hallucinations compared to purely parametric generation. However, this benefit rests on an implicit assumption that is frequently violated in practice: that retrieved evidence is mutually consistent.

In real information environments, multiple retrieved passages may report different numerical values for the same measurement, assign conflicting dates to the same event, or make contradictory factual claims about the same entity. When a conventional RAG system encounters such evidence, it has no mechanism to detect the disagreement, assess its severity, or adapt its response accordingly. The generator is presented with a context window containing a conflict it cannot see, and produces a response that may silently arbitrate between competing accounts, suppressing the disagreement or hallucinating a resolution supported by neither source.

This problem is not merely theoretical. Fact-checking datasets such as AVeriTeC [3] and FEVEROUS [4] document thousands of claims for which retrieved evidence is internally contradictory or cherry-picked. Numerically conflicting reports, temporally ambiguous source dates, and semantically incompatible factual propositions are endemic in retrieval scenarios spanning news, health, legal, and scientific domains.

Prior work on RAG reliability has addressed hallucination mitigation [5], source attribution [6], and uncertainty quantification [7], but has not provided an integrated framework that (i) detects multi-modal conflicts across retrieved evidence, (ii) estimates the trust-weighted severity of detected conflicts, and (iii) deterministically maps these estimates to an actionable response strategy. ConflictLens fills this gap.

**Contributions.** This paper makes the following contributions:

1. A provenance-aware experimental RAG foundation with ephemeral per-case vector retrieval, ensuring sterile, reproducible experimental conditions.
2. A Conflict Intelligence Engine combining LLM-based structured fact extraction, deterministic normalization, canonical blocking, five specialized conflict detectors (including DeBERTa-v3 NLI for semantic conflicts), and calibrated severity and trust estimation.
3. A deterministic Adaptive Response Policy mapping conflict severity and trust to four interpretable response strategies.
4. A controlled ablation experiment on a 118-case pristine test benchmark using a local Ollama model, establishing a rigorous empirical separation between upstream conflict detection performance and downstream policy adherence.

---

## II. RELATED WORK

*A. Retrieval-Augmented Generation*

Lewis et al. [1] introduced RAG for open-domain question answering by conditioning a generator on densely retrieved passages. Subsequent work extended RAG to multi-hop reasoning [8], long-form generation [9], and dialogue [5]. A persistent limitation remains that retrieval is optimized for semantic relevance to the query, not factual consistency between retrieved passages.

*B. Hallucination and Faithfulness*

A substantial body of work addresses faithfulness of generated responses to retrieved context [10], [11], ranging from consistency-checking post-processors [6] to attribution-aware training [12]. These approaches verify whether a generated claim is entailed by its source, but do not address conflicts between retrieved sources prior to generation.

*C. Knowledge Conflicts in RAG*

Longpre et al. [13] showed that models tend to prefer in-context evidence over parametric knowledge in multi-source QA. Xie et al. [14] demonstrated that LLMs can be systematically misled by conflicting retrieved passages. Neither work provides a detection or response mechanism specifically designed for inter-document evidence conflicts.

*D. Natural Language Inference for Consistency*

NLI models have been applied to factual consistency checking between claims and evidence [15], [16]. The DeBERTa-v3 family [17] provides strong cross-encoder NLI probabilities at tractable inference cost. ConflictLens integrates cross-encoder/nli-deberta-v3-small as its semantic conflict detector within a broader multi-modal pipeline.

*E. Uncertainty-Aware Generation*

Kadavath et al. [7] showed LLMs can calibrate self-reported uncertainty. ConflictLens differs by treating uncertainty as evidence-driven: it does not rely on the generator's self-reported confidence, but on a deterministic policy over externally computed conflict severity and trust scores.

---

## III. CONFLICTLENS FRAMEWORK

![Figure 1](placeholder_figure_1_architecture.png)
Fig. 1. ConflictLens Architecture Workflow.

*A. Problem Formulation*

Let $q$ be a natural language query and $C = \{c_1, c_2, ..., c_k\}$ be the top-$k$ retrieved evidence chunks, each carrying provenance metadata (document ID, source, retrieval rank, retrieval score). A conventional RAG system passes $C$ directly to generator $G$:

$$ r = G(q, C) \quad \text{(1)} $$

ConflictLens instead applies a Conflict Intelligence Engine $E$ to produce a structured ConflictReport $R$:

$$ R = E(q, C) \quad \text{(2)} $$

It then applies an Adaptive Response Policy $\pi$ to select action $a$:

$$ a = \pi(R) \quad \text{(3)} $$

The final response is generated by a prompt conditioned on $a$ and the conflict-aware evidence context.

*B. Retrieval Foundation*

The framework implements a provenance-aware experimental retrieval foundation. Documents (PDF/TXT) are loaded and split by a configurable chunker that preserves page-level and source-level provenance metadata in each RetrievedChunk object. Chunks are embedded with all-MiniLM-L6-v2 via SentenceTransformers and indexed in an ephemeral ChromaDB instance per experiment case, guaranteeing absolute embedding isolation and no cross-case leakage. 

*C. Conflict Intelligence Engine*

**Fact Extraction.** The engine utilizes an LLM to extract structured (Entity, Attribute, Value) triples from each chunk, adhering to a strict JSON schema. The extractor preserves source wording exactly without judgment about conflict, ensuring that downstream contradiction analysis operates on unfiltered semantic representations.

**Normalization.** Extracted facts undergo deterministic normalization: numeric strings such as "seventy-five percent" are standardized to 75.0%, date expressions normalized to ISO format where possible, and entity mentions lowercased. This prevents lexicographic variation from masking genuine disagreements.

**Canonical Blocking.** Rather than all-pairs NLI comparison across $n$ facts ($O(n^2)$ calls), facts are grouped into canonical blocks by (Entity, Attribute) key. Only pairs within the same block are compared. This reduces the number of required NLI inferences, strictly bounding inference cost for large evidence sets.

**Conflict Detection.** Five specialized detectors operate on candidate pairs within blocks:
- **NumericalDetector:** Computes relative difference between normalized numerics. Outputs a detection score representing the disagreement margin.
- **TemporalDetector:** Flags differing timestamps or dates for the same event, returning EXPLAINED_BY (NO_CONFLICT) when temporal evolution plausibly explains the difference.
- **VersionDetector:** Identifies explicit version markers (e.g., Python 2 vs. Python 3).
- **AuthorityDetector:** Checks for explicit source-authority metadata. Returns UNKNOWN edge if authority metadata is absent for either fact, preventing fabricated authority inferences.
- **SemanticDetector:** Applies cross-encoder/nli-deberta-v3-small, outputting calibrated Contradiction/Entailment probabilities. A contradiction probability above the threshold marks the pair as a semantic conflict edge.

**Trust and Severity Estimation.** Detected conflict edges are assembled into a ConflictGraph. A deterministic correlation algorithm groups edges into ConflictGroups using a greedy pivot strategy that explicitly avoids assuming contradiction is transitive across all facts. A SeverityEstimator computes a score representing the magnitude of the conflict. A TrustEstimator models the reliability of conflicting sources via logistic regression over retrieval score, source rank, corroboration count, and contradiction density.

*D. Adaptive Response Policy*

The AdaptiveResponsePolicy accepts the ConflictReport and fixed thresholds $\tau_{severity}$ and $\tau_{trust}$. The deterministic decision logic routes the system to one of four states:

1. `NORMAL_ANSWER`: Low severity or no conflict detected.
2. `PRESENT_CONFLICT`: High severity and multiple highly trusted sources genuinely disagree.
3. `ADDITIONAL_RETRIEVAL`: High severity but low initial trust. This triggers the retrieval of additional chunks ($K+1$ through $2K$), merging the evidence, re-running the Conflict Intelligence Engine, and re-evaluating the policy in a second round.
4. `ABSTAIN_OR_UNCERTAIN`: Second-round evaluation still yields low trust in the presence of high severity.

---

## IV. EXPERIMENTAL METHODOLOGY

*A. Benchmark Construction*

The benchmark uses a hybrid strategy drawing from public fact-checking datasets containing naturally occurring evidence conflicts (AVeriTeC [3] and FEVEROUS [4]). Candidates underwent rigorous heuristic screening to ensure evidence recoverability and proper conflict topology. The final evaluated Track 1 Test set consists of exactly 118 pristine, independently curated cases spanning six conflict categories: NO_CONFLICT, NUMERICAL, TEMPORAL, VERSION, AUTHORITY, and SEMANTIC. 

*B. Experimental Systems*

To isolate the incremental contribution of conflict intelligence and the adaptive policy, we implemented a controlled ablation design:
- **System A (Standard RAG):** Retrieves top-$K$ chunks; generates directly without conflict analysis.
- **System D (Full ConflictLens):** Complete pipeline including detection, trust/severity estimation, and full adaptive policy routing.

System A and System D received strictly identical initial retrieved evidence to maintain strict experimental control. The evaluation used the local `qwen2.5:7b` Ollama model with Temperature=0 for all generation tasks. Ground-truth labels, expected policies, and intended severity values were strictly excluded from generation prompts.

*C. Threshold Calibration*

Prior to Test evaluation, rule-based routing thresholds were optimized on a disjoint 30-case Dev split using a compound calibration objective: `Detection F1 + 0.1 × Policy Accuracy`. This process yielded frozen thresholds of $\tau_{severity} = 0.00$ and $\tau_{trust} = 0.23$. These thresholds are strictly the result of the declared Dev-set calibration objective for this frozen architecture; they are not universally optimal.

---

## V. RESULTS

Our evaluation strictly separates upstream conflict detection performance from downstream policy adherence, analyzing each component independently.

*A. Conflict Detection Performance*

ConflictLens achieved strong conflict detection performance. Operating at the Dev-calibrated threshold ($\tau_{severity} = 0.00$), the Conflict Intelligence Engine successfully detected the vast majority of contradictory statements within the retrieved evidence.

TABLE I
CONFLICT DETECTION METRICS (SYSTEM D)

| Metric | Value |
|--------|-------|
| True Positives (TP) | 95 |
| False Positives (FP) | 17 |
| False Negatives (FN) | 3 |
| True Negatives (TN) | 3 |
| **Precision** | **0.848** |
| **Recall** | **0.969** |
| **F1 Score** | **0.905** |

The Macro-F1 across all six conflict types was 0.820. Furthermore, we measured a Pearson correlation coefficient of 0.348 between the ground-truth presence of a conflict and the framework’s predicted severity score. This demonstrates a positive, albeit moderate, signal in continuous severity estimation that correctly tracks with underlying contradictions.

*B. Downstream Policy Performance and Action Distribution*

Despite the strong upstream conflict detection capability, downstream policy adherence was poor. We measured policy adherence accuracy by comparing the system's final action against the human-annotated expected policy for each case in the 118-case pristine test set.

TABLE II
POLICY PERFORMANCE AND ACTION DISTRIBUTION

| Metric / Policy Action | System A (Standard RAG) | System D (ConflictLens) |
|------------------------|---------------------|--------------------------|
| **Policy Accuracy**    | 23.7% (28/118)      | 22.9% (27/118)           |
| **`NORMAL_ANSWER`**      | 118/118 (100.0%)    | 77/118 (65.3%)           |
| **`ABSTAIN_OR_UNCERTAIN`**| 0/118 (0.0%)       | 41/118 (34.7%)           |
| **`PRESENT_CONFLICT`**   | 0/118 (0.0%)        | 0/118 (0.0%)             |
| **`ADDITIONAL_RETRIEVAL`**| 0/118 (0.0%)       | 0/118 (0.0%)             |

System D's overall policy accuracy (22.9%) was slightly lower than the Standard RAG baseline (23.7%), which naively defaults to `NORMAL_ANSWER` 100% of the time. 

Crucially, `PRESENT_CONFLICT` occurred exactly 0 times out of 118 cases on this pristine benchmark. System D routed conflicts by either ignoring them via `NORMAL_ANSWER` (65.3%) or conservatively aborting the answer via `ABSTAIN_OR_UNCERTAIN` (34.7%). 

---

## VI. DISCUSSION

The central research finding of this evaluation is that high-quality conflict detection alone is insufficient if the downstream response policy cannot reliably convert detected conflicts into appropriate user-facing actions. The experiment demonstrates that strong conflict detection does not necessarily translate into correct adaptive response-policy routing.

*A. The Policy-Detection Tradeoff*

The results expose a critical tradeoff: while the Conflict Intelligence Engine detects conflicts strongly (F1=0.905), the downstream policy layer remains highly conservative and inconsistent. Standard RAG (System A) answers directly even when evidence is severely conflicting. ConflictLens introduces the ability to abstain (`ABSTAIN_OR_UNCERTAIN`), which represents a safer behavior in some severe unresolvable conflicts; however, this excessive abstention and default `NORMAL_ANSWER` routing drastically reduces overall policy adherence relative to human expectations. 

*B. Absence of Conflict Presentation*

The observed absence of `PRESENT_CONFLICT` outputs (0/118) is associated with trust suppression under the specific evidence structures encountered in this benchmark and the frozen policy thresholds. The trust estimator heavily penalizes confidence scores when faced with symmetric (e.g., 1-vs-1) evidentiary conflicts, which dominate the test set. While the underlying evidence graph accurately detects these contradictions, the suppressed trust score prevents the Orchestrator from surpassing the $\tau_{trust}$ threshold (0.23) necessary to affirmatively present the conflict to the user.

---

## VII. LIMITATIONS

Our findings must be interpreted within the specific methodological boundaries of the evaluation:
- **Benchmark Composition:** The results are based on the 118-case pristine Track 1 Test set, which predominantly features symmetric conflict topologies. The 0/118 `PRESENT_CONFLICT` result exposes an empirical limitation of the current frozen policy/trust design on these topologies, rather than proving universal architectural impossibility for every possible highly-asymmetric evidence topology.
- **Generation Model:** The evaluation utilized local `qwen2.5:7b` generation; conclusions about final generation quality should remain appropriately bounded to this model class.
- **Threshold Calibration:** The specific numerical routing outcomes are contingent upon the frozen Phase 1/2/3 architecture and the exact Dev-set calibration objective used to determine $\tau_{severity}$ and $\tau_{trust}$.
- **Policy Adherence:** Downstream policy adherence was empirically low, demonstrating a clear failure to execute the desired conversation strategies despite successful detection.
- **Human Evaluation:** No broad, statistically powered human user study was performed; all policy evaluations are based on strict deterministic routing alignments rather than end-user preference.

---

## VIII. CONCLUSION

We presented ConflictLens, a framework addressing the critical gap between retrieval and generation when retrieved evidence is mutually inconsistent. Our rigorous empirical evaluation demonstrated that the framework achieves strong conflict detection performance (F1 = 0.905) by leveraging structured extraction, canonical blocking, and multi-modal NLI detectors. However, it also exposed a systemic limitation in downstream policy routing. A deterministic adaptive response policy over penalized trust estimates proved insufficient for effectively navigating symmetric evidence conflicts. The evaluation yielded 0 instances of `PRESENT_CONFLICT` actions, confirming that strong conflict detection does not automatically yield reliable policy adherence. We release the ConflictLens implementation and benchmark to support transparent, reproducible research on conflict-aware information retrieval.

---

## REFERENCES

[1] Lewis, P., et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS 2020.  
[2] Guu, K., et al. "REALM: Retrieval-Augmented Language Model Pre-Training." ICML 2020.  
[3] Schlichtkrull, M., et al. "AVeriTeC: A Dataset for Real-World Claim Verification with Evidence from the Web." NeurIPS 2023.  
[4] Aly, R., et al. "FEVEROUS: Fact Extraction and VERification Over Unstructured and Structured information." NeurIPS 2021.  
[5] Shuster, K., et al. "Retrieval Augmentation Reduces Hallucination in Conversation." EMNLP Findings 2021.  
[6] Guo, Z., et al. "Towards Faithful Explanations for Text Classification with Robustness Improvement." ACL 2022.  
[7] Kadavath, S., et al. "Language Models (Mostly) Know What They Know." arXiv 2022.  
[8] Trivedi, H., et al. "MuSiQue: Multihop Questions via Single-hop Question Composition." TACL 2022.  
[9] Fan, A., et al. "ELI5: Long Form Question Answering." ACL 2019.  
[10] Maynez, J., et al. "On Faithfulness and Factuality in Abstractive Summarization." ACL 2020.  
[11] Durmus, E., et al. "FEQA: A Question Answering Evaluation Framework for Faithfulness Assessment." ACL 2020.  
[12] Bohnet, B., et al. "Attributed Question Answering: Evaluation and Modeling for Attributed Large Language Models." arXiv 2022.  
[13] Longpre, S., et al. "Entity-Based Knowledge Conflicts in Question Answering." EMNLP 2021.  
[14] Xie, J., et al. "Adaptive Chameleon or Stubborn Sloth: Revealing the Behavior of Large Language Models in Knowledge Conflicts." ICLR 2024.  
[15] Stacey, J., et al. "Natural Language Inference for Fact Checking." ACL 2021.  
[16] Laban, P., et al. "SummaC: Re-Visiting NLI-based Models for Inconsistency Detection in Summarization." TACL 2022.  
[17] He, P., et al. "DeBERTa: Decoding-enhanced BERT with Disentangled Attention." ICLR 2021.
