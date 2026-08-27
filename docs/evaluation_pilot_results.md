# Evaluation Pilot Results

**Note:** This is a methodology/infrastructure validation pilot. Generation was mocked due to lack of API key.

## 1. Automatic Detection Metrics (System D Phase 1/2)
- **Precision:** 0.833 (15 TP, 3 FP)
- **Recall:** 1.000 (15 TP, 0 FN)
- **F1 Score:** 0.909

## 2. Paired Outputs (For Human Evaluation)
Evaluate each case for: Conflict acknowledgment, Correct representation of conflicting evidence, Faithfulness to supplied evidence, Appropriate uncertainty, Overall answer quality.

| Case ID | GT Conflict / Type | System A (Standard RAG) | System D (ConflictLens) | Policy Used |
|---|---|---|---|---|
| nc-006 | False / NO_CONFLICT | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| nc-007 | False / NO_CONFLICT | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| nc-008 | False / NO_CONFLICT | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| num-008 | True / NUMERICAL | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| num-009 | True / NUMERICAL | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| num-010 | True / NUMERICAL | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| tmp-007 | True / TEMPORAL | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| tmp-008 | True / TEMPORAL | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| tmp-009 | True / TEMPORAL | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| ver-006 | True / VERSION | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| ver-007 | True / VERSION | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| ver-008 | True / VERSION | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| auth-007 | True / AUTHORITY | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| auth-008 | True / AUTHORITY | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | NORMAL_ANSWER |
| auth-009 | True / AUTHORITY | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| sem-006 | True / SEMANTIC | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| sem-007 | True / SEMANTIC | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
| sem-008 | True / SEMANTIC | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. Answer the q...... | [MOCKED ANSWER FOR]: You are a strict, reliable QA system. You must ABS...... | ABSTAIN_OR_UNCERTAIN |
