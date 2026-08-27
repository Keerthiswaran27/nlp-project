# Annotation Protocol Revision Report

**STATUS**: HUMAN ANNOTATION PROTOCOL FROZEN

This report documents the targeted revisions made to the ConflictLens annotation guidelines based on observations from the 20-case AI preliminary pilot review. These revisions safeguard the integrity of the human ground-truth generation process.

### 1. Issues Discovered in the AI Pilot
The preliminary review exposed several complexities in the candidate queue, particularly originating from the AVeriTeC dataset schema:
*   **Incomplete Evidence**: Frequent presence of single-word evidence items (e.g., "Yes" or "No") lacking sufficient context for independent review.
*   **Related-but-Non-Conflicting Evidence**: Sources discussing the same general topic but answering fundamentally different implied questions.
*   **Taxonomy Ambiguity**: Difficulties cleanly separating `TEMPORAL` conflicts from `VERSION` conflicts (e.g., patent dates vs. continuation patents).
*   **Semantic Overreach**: The temptation to classify minor terminological differences as full `SEMANTIC` conflicts.

### 2. Guideline Changes
The `benchmark_annotation_guidelines.md` document has been formally updated with a strict, sequential decision tree. Annotators are now structurally forced to pass a context-sufficiency check and an entity-alignment check before evaluating conflict presence.

### 3. New Decision Rules
New rules were explicitly codified for specific edge cases:
*   **Insufficient Evidence**: Automatically defaults to `UNCERTAIN` for conflict existence, `NOT_APPLICABLE` for type and severity, and `ABSTAIN_OR_UNCERTAIN` for policy action.
*   **Related / Complementary Evidence**: Defaults to `NO_CONFLICT`.
*   **Semantic Boundary**: Explicitly states that wording/framing differences are not conflicts unless the propositions cannot both be reasonably true.

### 4. Temporal vs. Version Distinction
A deterministic boundary was codified:
*   **TEMPORAL**: Pertains strictly to *when* the same underlying event or attribute occurred.
*   **VERSION**: Must explicitly reference different editions, releases, or versions of an artifact.
*   If indistinguishable, annotators must mark `UNCERTAIN` rather than guessing.

### 5. Insufficient-Evidence Handling
Evidence strings shorter than a proposition or lacking context (the "Yes"/"No" problem) must trigger the `UNCERTAIN` pipeline to prevent hallucinated conflict classifications.

### 6. Authority Safeguards
A strict anti-bias rule was introduced regarding source authority. Annotators are forbidden from inferring credibility based on domain stereotypes (e.g., assuming a government site is trustworthy). Authority conflicts are only valid if the evidence text itself relies on source-role disagreements.

### 7. Human Checklist
A unified, one-page human annotation checklist (`docs/human_annotation_checklist.md`) was created to ensure annotators verify all 11 critical constraints before submitting a candidate.

### 8. Confirmation of Protocol Integrity
I confirm that:
*   No new human annotations were generated during this revision.
*   The original human annotation schemas (`annotator_1.jsonl`, `annotator_2.jsonl`, `adjudicated.jsonl`) remain strictly empty/unmodified.
*   The preliminary AI annotations remain quarantined in `ai_preliminary_annotator.jsonl` and are not utilized as ground truth.

### 9. Confirmation of Architectural Stability
I confirm that Phase 1 (Experimental RAG), Phase 2 (Conflict Intelligence Engine), and Phase 3 (Adaptive Policy) remain perfectly frozen. The overarching taxonomy definitions were preserved; only procedural scaffolding was enhanced.
