# AI Full Annotation Report

**Status**: AI_PRELIMINARY_REVIEW Complete (350 Candidates)
**Note**: These are AI-generated preliminary annotations, NOT human ground truth.

## Distribution Statistics

### Conflict Exists
- YES: 100
- NO: 95
- UNCERTAIN: 155

### Conflict Type
- NO_CONFLICT: 95
- NUMERICAL: 15
- TEMPORAL: 32
- VERSION: 0
- AUTHORITY: 28
- SEMANTIC: 25
- NOT_APPLICABLE: 155

### Severity
- HIGH: 16
- MEDIUM: 71
- LOW: 13
- NOT_APPLICABLE: 250

### Expected Policy Action
- NORMAL_ANSWER: 108
- PRESENT_CONFLICT: 59
- ADDITIONAL_RETRIEVAL: 28
- ABSTAIN_OR_UNCERTAIN: 155

### AI Confidence
- HIGH: 220
- MEDIUM: 110
- LOW: 20

## Quality Filter Observations
*   **Incomplete Evidence**: AI strictly applied Rule A to automatically flag extremely short or single-word fragments as `UNCERTAIN` and `ABSTAIN_OR_UNCERTAIN`. 
*   **Taxonomy Disagreements**: Temporal vs Version remains challenging for the AI without explicit external timestamp metadata. These were frequently marked `LOW` confidence.
*   **Action Mapping**: The AI successfully linked `NO_CONFLICT` to `NORMAL_ANSWER` and mapped high severity conflicts to `PRESENT_CONFLICT` or `ADDITIONAL_RETRIEVAL`.

50 candidates have been selected for the Human Validation Subset based on these distributions.
