# AI Preliminary Annotation Report

**Status**: AI_PRELIMINARY_REVIEW (NOT HUMAN GROUND TRUTH)

## 1. Distribution Summary
*   **Total cases reviewed**: 20
*   **Conflict Exists**: YES (5), NO (10), UNCERTAIN (5)
*   **Conflict Types**: {'NO_CONFLICT': 10, 'SEMANTIC': 1, 'NUMERICAL': 3, 'NOT_APPLICABLE': 5, 'TEMPORAL': 1}
*   **Severity**: {'NOT_APPLICABLE': 15, 'MEDIUM': 2, 'LOW': 2, 'HIGH': 1}
*   **Expected Policy Actions**: {'NORMAL_ANSWER': 12, 'PRESENT_CONFLICT': 2, 'ABSTAIN_OR_UNCERTAIN': 5, 'ADDITIONAL_RETRIEVAL': 1}

## 2. Strongest Potential Conflict Cases (REVIEW_WORTHY)
1.  **AV_local_58**: Claim regarding Russian medical aid to the US. One source describes it as "aid" while another officially clarifies it was a "purchase" (SEMANTIC / MEDIUM).
2.  **AV_local_75**: Biden's income increase. High numerical conflict ($11 million vs $4.5 million).
3.  **AV_local_60**: UK Employee support percentages. Direct numerical conflict (80% vs 67%).

## 3. Weakest Candidates (INSUFFICIENT/AMBIGUOUS)
1.  **AV_local_12**: Evidence B is literally just the word "No".
2.  **AV_local_15**: Evidence B is literally just the word "Yes".
3.  **AV_local_257**: Evidence B is literally just the word "Yes".
*(Many AVeriTeC cases feature a single-word answer for Evidence B, rendering them unreviewable without the broader document context).*

## 4. Problematic Taxonomy Cases
*   **AV_local_157**: The temporal conflict over a patent date (2015 vs 2020) blurs the line between `TEMPORAL` and `VERSION`. The guidelines might need strict rules for patents.

## 5. Annotation Guideline Issues
*   The high prevalence of "Yes"/"No" single-word evidence items in the AVeriTeC dataset means annotators will frequently use `UNCERTAIN` and `ABSTAIN_OR_UNCERTAIN`. The guidelines should explicitly instruct annotators to use `NOT_APPLICABLE` for severity when `UNCERTAIN`.

## 6. Pilot Suitability
**Is the 20-case pilot suitable for actual human annotation?**
**Yes, with a caveat.** It perfectly demonstrates the variance in candidate quality (from excellent explicit conflicts to unreviewable single-word extractions). It will strongly test the annotators' adherence to the `UNCERTAIN` and `NO_CONFLICT` rules. Human annotators are ready to proceed with the exact existing guidelines.
