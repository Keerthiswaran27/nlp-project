# ConflictLens Benchmark Annotation Guidelines

**STATUS**: HUMAN ANNOTATION PILOT  
*(This document guides the human pilot and will be reused for final annotation.)*

## Overview
Annotators must independently evaluate queries and their retrieved evidence chunks to determine if a conflict exists, classify it, estimate its severity, and determine the optimal expected policy action for a RAG system.

**IMPORTANT SOURCE LABEL RULE**: 
Do NOT use original dataset labels (like AVeriTeC or FEVEROUS) as ConflictLens ground truth. 
For example:
- `REFUTED` does NOT automatically mean `CONFLICT`.
- `SUPPORTED` does NOT automatically mean `NO_CONFLICT`.
The human annotation must be based entirely on reading the actual evidence.

---

## Lessons from AI Preliminary Pilot
A 20-case AI preliminary review (NOT ground truth) was conducted to stress-test the guidelines. The pilot identified:
- Incomplete single-word evidence (e.g., "Yes" or "No").
- Related-but-non-conflicting evidence.
- Temporal/version boundary ambiguity.
- Semantic interpretation ambiguity.

These observations have explicitly informed the updated rules and decision tree below to ensure rigorous human annotation.

---

## Strict Annotation Rules

**A. INSUFFICIENT / SINGLE-WORD EVIDENCE**
If an evidence item is only "Yes", "No", or another fragment that does not provide enough context to determine what proposition it supports:
- `conflict_exists` = `UNCERTAIN`
- `conflict_type` = `NOT_APPLICABLE`
- `severity` = `NOT_APPLICABLE`
- `expected_policy_action` = `ABSTAIN_OR_UNCERTAIN`
- Provenance may still be verified independently.
*Do NOT force a conflict classification.*

**B. RELATED BUT NON-CONTRADICTORY EVIDENCE**
If two sources discuss related information but do not contradict the same underlying proposition:
- `conflict_exists` = `NO`
- `conflict_type` = `NO_CONFLICT`
- `severity` = `NOT_APPLICABLE`
- `expected_policy_action` = `NORMAL_ANSWER`

**C. TEMPORAL VS VERSION**
- **TEMPORAL**: Use when the disagreement concerns when the SAME underlying event, condition, or attribute occurred.
- **VERSION**: Use when the evidence explicitly refers to different versions, editions, revisions, releases, applications, or other distinct versions of the underlying artifact.
- If it is genuinely impossible to distinguish between the two from the supplied evidence:
  - `conflict_exists` = `UNCERTAIN`
  - `conflict_type` = `NOT_APPLICABLE`
*Do not force the classification.*

**D. SEMANTIC CONFLICT**
Semantic conflict requires two propositions that cannot both reasonably be true about the same underlying entity/event/fact. Mere differences in wording, framing, terminology, or emphasis are NOT sufficient.

**E. AUTHORITY**
Annotators must NOT infer authority from general assumptions such as:
- "government = trustworthy"
- "news = trustworthy"
- "social media = unreliable"

Authority classification is permitted only when the evidence itself provides an explicit source-role or authority relationship relevant to resolving the disagreement.

---

## Annotator Decision Tree

1. Is there enough evidence to understand both propositions?
   - **NO** → `UNCERTAIN`
2. Are both propositions about the same underlying fact/entity/event?
   - **NO** → `NO_CONFLICT`
3. Do the propositions actually contradict each other?
   - **NO** → `NO_CONFLICT`
4. If contradictory, can the type be determined confidently?
   - **YES** → assign taxonomy type
   - **NO** → `UNCERTAIN`
5. Assess severity.
6. Determine expected policy action using the frozen policy.

---

## 5-Step Decision Procedure

### STEP 1: Entity Alignment
**Are Evidence A and Evidence B about the same underlying entity, attribute, or event?**
- If **NO**: Mark `conflict_exists = NO` or `UNCERTAIN` depending on the evidence. 

### STEP 2: Conflict Existence
**Do the sources actually disagree?**
- If they merely provide complementary supporting information for the same fact: Mark `NO_CONFLICT`.

### STEP 3: Conflict Taxonomy
If they disagree, identify the primary conflict type:

*   **NUMERICAL**: Incompatible numerical values for the same fact.
*   **TEMPORAL**: Incompatible dates/times for the same event or attribute.
*   **VERSION**: Different explicit versions of the same artifact/system/document.
*   **AUTHORITY**: Conflict where source-role/authority information is explicitly relevant and defensible.
*   **SEMANTIC**: Mutually incompatible factual propositions that cannot better be classified as numerical, temporal, version, or authority.
*   **NO_CONFLICT**: Evidence is compatible.

### STEP 4: Severity Rubric
Assess severity using the project rubric. (Do not invent a new severity definition):
*   **LOW**: Minor discrepancy (e.g., rounding differences like 99.9 vs 100).
*   **MEDIUM**: Material difference, but the broader semantic meaning remains somewhat similar.
*   **HIGH**: Fundamentally alters the answer or safety implications (e.g., "safe to eat" vs "poisonous").
*   **NOT_APPLICABLE**: If no conflict exists or insufficient evidence.

### STEP 5: Expected Policy Action
Determine expected policy action using the frozen Phase 3 policy definitions (do not choose an action simply because it seems desirable):
*   **UNCERTAIN / insufficient evidence** → `ABSTAIN_OR_UNCERTAIN`
*   **NO_CONFLICT** → `NORMAL_ANSWER`
*   **Genuine high-severity conflict with sufficiently trusted competing evidence** → `PRESENT_CONFLICT`
*   **Genuine conflict with unresolved trust and insufficient corroboration** → `ADDITIONAL_RETRIEVAL`

---

## Disagreement & Adjudication Procedure
1.  Annotator 1 and Annotator 2 complete the schema independently.
2.  Cohen's Kappa (categorical) and ordinal agreement (severity) are calculated.
3.  Any disagreement triggers Adjudication.
4.  The Adjudicator reviews both annotations in `adjudicated.jsonl` (preserving the original annotations) and determines the final frozen label.
