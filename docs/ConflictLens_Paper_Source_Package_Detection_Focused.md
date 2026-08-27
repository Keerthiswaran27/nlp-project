STATUS: FINAL PAPER SOURCE OF TRUTH

# ConflictLens: A Framework for Knowledge Conflict Detection and Characterization in Retrieval-Augmented Generation

**[Author Names — Anonymized for Blind Review]**  
**[Institution — Anonymized for Blind Review]**

---

*Abstract*—Retrieval-Augmented Generation (RAG) systems improve factual grounding by conditioning language model responses on retrieved evidence. However, conventional retrievers optimize for semantic relevance rather than factual consistency, and may surface contradictory evidence from multiple sources without any mechanism to detect or resolve the disagreement. We present **ConflictLens**, a conflict-aware RAG framework designed to systematically detect, characterize, and assess knowledge conflicts prior to generation. The primary contribution of ConflictLens is a robust Conflict Intelligence Engine that extracts structured triples from retrieved chunks, normalizes and canonically blocks facts to bound NLI inference cost, and applies five specialized conflict detectors. Detected conflicts are organized into a conflict graph, clustered by a deterministic correlation algorithm, and assessed for severity and source trust. Evaluated on a 118-case pristine Track 1 Test benchmark spanning six conflict categories, ConflictLens achieves strong conflict detection performance with an F1 score of 0.905, a recall of 0.969, and a Macro-F1 of 0.820 across diverse conflict types. As an experimental extension, we implemented a deterministic downstream response policy, which revealed significant limitations in converting detected conflicts into actionable conversational strategies (achieving only 22.9% policy adherence). This paper highlights the critical distinction between upstream conflict detection success and the open challenge of downstream conflict resolution and policy routing in RAG environments.

*Index Terms*—Retrieval-Augmented Generation, Knowledge Conflicts, Natural Language Inference, Conflict Detection, Fact Extraction, Trust Estimation.

---

## I. INTRODUCTION

Retrieval-Augmented Generation has become a dominant paradigm for grounding large language model outputs in externally retrieved evidence [1], [2]. By conditioning generation on a context window of retrieved passages, RAG systems substantially reduce the rate of unsupported hallucinations compared to purely parametric generation. However, this benefit rests on an implicit assumption that is frequently violated in practice: that retrieved evidence is mutually consistent.

In real information environments, multiple retrieved passages may report different numerical values for the same measurement, assign conflicting dates to the same event, or make contradictory factual claims about the same entity. When a conventional RAG system encounters such evidence, it has no mechanism to detect the disagreement or assess its severity. The generator is presented with a context window containing a conflict it cannot see, and produces a response that may silently arbitrate between competing accounts, suppressing the disagreement or hallucinating a resolution supported by neither source.

This problem is not merely theoretical. Fact-checking datasets such as AVeriTeC [3] and FEVEROUS [4] document thousands of claims for which retrieved evidence is internally contradictory or cherry-picked. Numerically conflicting reports, temporally ambiguous source dates, and semantically incompatible factual propositions are endemic in retrieval scenarios spanning news, health, legal, and scientific domains.

Prior work on RAG reliability has addressed hallucination mitigation [5], source attribution [6], and uncertainty quantification [7], but has not provided an integrated framework to detect multi-modal conflicts across retrieved evidence or estimate the trust-weighted severity of those detected conflicts. ConflictLens addresses this gap.

**Contributions.** This paper focuses on the structural detection and characterization of knowledge conflicts, making the following contributions:

1. A robust Conflict Intelligence Engine combining LLM-based structured fact extraction, deterministic normalization, and canonical blocking.
2. The integration of five specialized conflict detectors (Numerical, Temporal, Version, Authority, and Semantic using DeBERTa-v3 NLI) to bound inference cost and accurately classify contradiction types.
3. A calibrated severity and trust estimation algorithm operating over a deterministically clustered conflict graph.
4. A rigorous evaluation on a 118-case pristine test benchmark demonstrating strong conflict detection (F1=0.905).
5. An experimental exploration of a downstream Adaptive Response Policy, exposing the structural difficulty of converting high-recall detection into safe user-facing conversational strategies.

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

---

## III. CONFLICTLENS FRAMEWORK

![Figure 1](placeholder_figure_1_architecture.png)
Fig. 1. ConflictLens Architecture Workflow, emphasizing the Conflict Intelligence Engine.

*A. Problem Formulation*

Let $q$ be a natural language query and $C = \{c_1, c_2, ..., c_k\}$ be the top-$k$ retrieved evidence chunks, each carrying provenance metadata (document ID, source, retrieval rank, retrieval score). A conventional RAG system passes $C$ directly to generator $G$:

$$ r = G(q, C) \quad \text{(1)} $$

ConflictLens interrupts this direct flow. It applies a Conflict Intelligence Engine $E$ to produce a structured ConflictReport $R$, establishing the topology, severity, and trust of the contradictions within $C$:

$$ R = E(q, C) \quad \text{(2)} $$

*B. Fact Extraction and Normalization*

The engine utilizes an LLM to extract structured (Entity, Attribute, Value) triples from each chunk, adhering to a strict JSON schema. The extractor preserves source wording exactly without judgment about conflict. 

Extracted facts then undergo deterministic normalization: numeric strings are standardized to float percentages or absolute values, date expressions normalized to ISO format where possible, and entity mentions lowercased. This prevents superficial lexicographic variation from masking genuine disagreements.

*C. Canonical Blocking*

Rather than performing all-pairs NLI comparisons across $n$ facts ($O(n^2)$ calls), facts are grouped into canonical blocks by their (Entity, Attribute) key. Only pairs within the same block are evaluated for conflict. This reduces the number of required NLI inferences to $O(b^2)$ per block, strictly bounding the computational cost for large evidence sets.

*D. Multi-Modal Conflict Detection*

Five specialized detectors operate on candidate pairs within blocks to characterize the exact nature of the contradiction:
- **NumericalDetector:** Computes relative difference between normalized numerics, outputting a detection score representing the disagreement margin.
- **TemporalDetector:** Flags differing timestamps or dates for the same event, returning EXPLAINED_BY (NO_CONFLICT) when temporal evolution logically resolves the difference.
- **VersionDetector:** Identifies explicit version markers (e.g., Python 2 vs. Python 3).
- **AuthorityDetector:** Checks for explicit source-authority metadata, returning an UNKNOWN edge if authority metadata is absent, thereby preventing fabricated authority inferences.
- **SemanticDetector:** Applies cross-encoder/nli-deberta-v3-small, outputting calibrated Contradiction/Entailment probabilities. A contradiction probability above the threshold marks the pair as a semantic conflict edge.

*E. Trust and Severity Estimation*

Detected conflict edges are assembled into a ConflictGraph. A deterministic correlation algorithm groups edges into ConflictGroups using a greedy pivot strategy that explicitly avoids assuming contradiction is transitive across all facts. 

A SeverityEstimator computes a score representing the magnitude of the conflict. A TrustEstimator models the reliability of conflicting sources via logistic regression over retrieval score, source rank, corroboration count, and contradiction density.

*F. Experimental Downstream Policy*

To explore the practical utility of the generated ConflictReport, we implemented a deterministic Adaptive Response Policy routing system. The policy evaluates the report against defined thresholds ($\tau_{severity}$ and $\tau_{trust}$) and selects one of four strategies: `NORMAL_ANSWER`, `PRESENT_CONFLICT`, `ADDITIONAL_RETRIEVAL`, or `ABSTAIN_OR_UNCERTAIN`. 

---

## IV. EXPERIMENTAL METHODOLOGY

*A. Benchmark Construction*

The benchmark was constructed by sourcing candidate knowledge conflicts from the AVeriTeC fact-checking dataset [3]. (FEVEROUS [4] was explored as background motivation but excluded due to irrecoverable database dependencies). An initial pool of 350 AVeriTeC candidates underwent deterministic heuristic screening (filtering for evidence length, single-word answers, and duplicate passages). The final evaluated Track 1 Test set consists of exactly 118 pristine cases spanning six categories (NO_CONFLICT, NUMERICAL, TEMPORAL, VERSION, AUTHORITY, and SEMANTIC), which were manually adjudicated to ensure proper conflict topology.

*B. Experimental Systems*

We implemented a controlled ablation design to evaluate both detection success and policy adherence:
- **System A (Standard RAG):** Retrieves top-$K$ chunks; generates directly without conflict analysis.
- **System D (Full ConflictLens):** Processes the evidence through the Conflict Intelligence Engine and attempts to apply the experimental Adaptive Response Policy.

System A and System D received strictly identical initial retrieved evidence. The evaluation used the local `qwen2.5:7b` Ollama model with Temperature=0 for all generation tasks. 

*C. Threshold Calibration*

Prior to Test evaluation, the experimental policy thresholds were optimized on a disjoint 30-case Dev split using the objective: `Detection F1 + 0.1 × Policy Accuracy`. This process yielded frozen thresholds of $\tau_{severity} = 0.00$ and $\tau_{trust} = 0.23$. These thresholds are strictly the result of this calibration objective and are not claimed to be universally optimal.

---

## V. RESULTS

Our evaluation prioritizes the framework's primary contribution: upstream conflict detection. We subsequently report the outcomes of the downstream policy routing as an exploration of system limitations.

*A. Conflict Detection Performance*

ConflictLens achieved highly robust conflict detection performance. Operating at the Dev-calibrated threshold, the Conflict Intelligence Engine successfully detected the vast majority of contradictory statements within the retrieved evidence.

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

The framework proved highly sensitive, achieving a 0.969 recall rate. The Macro-F1 across all six conflict types was 0.820, demonstrating consistency across numerical, temporal, and semantic disagreements. Furthermore, we measured a Pearson correlation coefficient of 0.348 between the ground-truth presence of a conflict and the framework’s predicted continuous severity score.

*B. Exploratory Downstream Policy Performance*

While the upstream detection engine excelled, the experimental downstream Adaptive Response Policy revealed significant limitations in conversational routing. We measured policy adherence accuracy by comparing the system's final action against the human-annotated expected policy for each case.

TABLE II
POLICY PERFORMANCE AND ACTION DISTRIBUTION

| Metric / Policy Action | System A (Standard RAG) | System D (ConflictLens) |
|------------------------|---------------------|--------------------------|
| **Policy Accuracy**    | 23.7% (28/118)      | 22.9% (27/118)           |
| **`NORMAL_ANSWER`**      | 118/118 (100.0%)    | 77/118 (65.3%)           |
| **`ABSTAIN_OR_UNCERTAIN`**| 0/118 (0.0%)       | 41/118 (34.7%)           |
| **`PRESENT_CONFLICT`**   | 0/118 (0.0%)        | 0/118 (0.0%)             |
| **`ADDITIONAL_RETRIEVAL`**| 0/118 (0.0%)       | 0/118 (0.0%)             |

System D's overall policy accuracy (22.9%) was slightly lower than the Standard RAG baseline (23.7%), which naively defaults to `NORMAL_ANSWER` 100% of the time. System D heavily favored avoiding the conflict entirely (routing 34.7% of cases to `ABSTAIN_OR_UNCERTAIN`) rather than actively resolving or presenting it.

---

## VI. DISCUSSION

The primary finding of this research is that high-fidelity conflict detection within complex RAG environments is achievable through a structured intelligence engine (F1=0.905). By bounding NLI inference with canonical blocking and specializing the detectors, ConflictLens successfully maps the topology of contradictory evidence.

*A. The Detection-Policy Chasm*

However, the experimental policy results expose a critical chasm between detecting a conflict and successfully acting upon it. High-quality conflict detection alone is insufficient if the downstream response policy cannot reliably convert detected conflicts into appropriate user-facing actions. Standard RAG (System A) answers directly even when evidence is severely conflicting. While ConflictLens successfully detects these issues, its downstream policy layer is too brittle to handle them optimally, favoring excessive abstention over nuanced conflict presentation.

*B. Trust Suppression in Symmetric Conflicts*

The most notable failure of the downstream policy was the complete absence of `PRESENT_CONFLICT` outputs (0/118). This is not a mathematical impossibility of the architecture, but rather an empirical limitation tied to trust suppression under the specific evidence structures encountered in this benchmark. The test set is dominated by symmetric (e.g., 1-vs-1) evidentiary conflicts. The trust estimator heavily penalizes confidence scores when faced with these symmetric contradictions. Consequently, the suppressed trust score prevents the Orchestrator from surpassing the $\tau_{trust}$ threshold (0.23) necessary to affirmatively present the conflict to the user.

---

## VII. LIMITATIONS

Our findings must be interpreted within the specific methodological boundaries of the evaluation:
- **Benchmark Composition:** The results are based on the 118-case pristine Track 1 Test set, which predominantly features symmetric conflict topologies. 
- **Downstream Policy Adherence:** The 22.9% policy accuracy and 0/118 `PRESENT_CONFLICT` metric clearly indicate that the current deterministic policy/trust design is insufficient. The framework does not solve end-to-end RAG conflict resolution, but rather provides the necessary upstream detection foundation.
- **Generation Model:** The evaluation utilized local `qwen2.5:7b` generation; conclusions about final generation quality remain bounded to this model class.
- **Threshold Calibration:** The specific numerical routing outcomes are contingent upon the exact Dev-set calibration objective used to freeze $\tau_{severity}$ and $\tau_{trust}$.

---

## VIII. CONCLUSION

We presented ConflictLens, a framework focused on the detection and characterization of knowledge conflicts in Retrieval-Augmented Generation. By implementing a Conflict Intelligence Engine utilizing structured extraction, canonical blocking, and multi-modal conflict detectors, the framework achieved strong upstream contradiction detection performance (F1 = 0.905, Recall = 0.969) across diverse conflict types. We also demonstrated the significant challenges of downstream conflict resolution: our experimental response policy struggled to convert successful detections into accurate conversational actions, highlighting trust-suppression limitations on symmetric evidence. ConflictLens establishes a robust detection foundation, paving the way for future research to bridge the gap between identifying evidence contradictions and safely communicating them to users.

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

---

## FINAL VERIFIED FACTS FOR CLAUDE

*   **Benchmark Provenance:** The 118-case Track 1 Test set is derived strictly from a 350-case subset of AVeriTeC. It underwent deterministic screening (removing short/duplicate evidence) and manual human adjudication. FEVEROUS was explored but excluded from the final test set due to irrecoverable SQLite dependencies.
*   **Framework Scope:** The primary contribution is upstream conflict detection via the Conflict Intelligence Engine (extraction, normalization, canonical blocking, multi-modal detectors). The downstream Adaptive Response Policy is an exploratory extension demonstrating system limitations.
*   **Detection Metrics:** On the 118-case pristine test set: F1 = 0.905, Precision = 0.848, Recall = 0.969, Macro-F1 = 0.820, Severity Pearson Correlation = 0.348.
*   **Calibration Procedure:** Thresholds ($\tau_{severity}=0.00$, $\tau_{trust}=0.23$) are frozen outputs explicitly derived from a disjoint 30-case Dev split using a grid-search objective (Detection F1 + 0.1 * Policy Accuracy). They are not universally optimal.
*   **Limitations:** Downstream policy accuracy was poor (22.9%). The policy generated `PRESENT_CONFLICT` 0/118 times. This is not a mathematical impossibility of the framework, but an empirical failure mode associated with trust-suppression on the symmetric (1-vs-1) conflict topologies dominant in the benchmark.
