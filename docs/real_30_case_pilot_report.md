# ConflictLens 30-Case Human Validation Pilot

**Status:** Awaiting Human Annotation  
**Queue file:** `data/benchmark/benchmark_v1/annotations/real_human_pilot_30.jsonl`

---

## 1. Original Queue Size
The real-world candidate screening pipeline identified **118** viable candidates from the surviving AVeriTeC pool.

## 2. Selected Pilot Size
**30 candidates** were selected for this human validation pilot to optimize human workload while ensuring the quality of the engineering validation.

## 3. Selection Methodology
To guarantee maximum scientific defensibility for the pilot, the 30 cases were selected deterministically based on evidence quality:
- **Prioritized Tier-1 candidates (29 cases):** These contain the strongest, most explicit numerical, temporal, and semantic disagreements and independent source URLs.
- **Top Tier-2 candidate (1 case):** The highest-scoring Tier-2 case (measured by total evidence word count) was included to reach exactly 30.
- All AI predictions, dataset labels, suggested severities, and confidences were systematically **stripped** from the queue payload. The annotator will see only raw evidence.

## 4. Candidate Distribution
Based on the prior deterministic signals (not ground truth), this pilot contains approximately:
- 18 strong numerical conflict candidates
- 1 temporal conflict candidate
- 6 semantic conflict candidates
- 4 strong NO_CONFLICT controls (corroborating sources)
- 1 general/ambiguous case from Tier 2

## 5. Evidence-Quality Distribution
- **Tier 1 (Strong explicit signals + high word count + multi-source):** 29 cases
- **Tier 2 (Moderate signals):** 1 case

## 6. Domain Distribution
A diverse mix of political, health (e.g., COVID-19 rules), social, and economic topics.

## 7. Why these 30 were selected
These 30 cases offer the highest probability of yielding a genuine, verifiable `REAL` inter-document conflict or `NO_CONFLICT` control. They have the most complete evidence strings and clearest points of disagreement (e.g., explicitly reporting 80% vs. 67% wage support). 

## 8. Why the remaining 88 were deferred
The remaining 88 candidates in the 118-case queue (mostly Tier 2 and Tier 3) have less substantial evidence strings or lack deterministic conflict indicators. While they may still yield valid conflicts, reviewing them has a lower return-on-investment per hour of human annotation. They are deferred unless the 30-case pilot proves insufficient for engineering validation.

---

## 9. Human Annotation Instructions

You are acting as **Annotator 1**. 

Your central guiding question is:
> **"Do Evidence A and Evidence B make incompatible claims about the SAME underlying fact?"**

Do **NOT** ask yourself:
- "Is the original claim true or false?"
- "Does AVeriTeC call the claim REFUTED?"
- "Did the AI predict a conflict?"

You will see only the original claim, Evidence A, Evidence B, and the source URLs. You must judge the conflict solely based on reading the text.

### Available Keyboard Shortcuts
- **C** = CONFLICT
- **N** = NO CONFLICT
- **U** = UNCERTAIN
- **BACK** = Return to the previous case
- **ENTER** = Skip optional text questions

*The tool saves immediately after every completed case. You can exit safely at any time, and the script will automatically resume from your last uncompleted case.*

## 10. Exact command to start annotation

Open your terminal and run:

```bash
.\venv\Scripts\python.exe experiments\annotate_real_pilot.py
```

## 11. Confirmation of Blinding
✅ **CONFIRMED:** The `annotate_real_pilot.py` CLI script and the `real_human_pilot_30.jsonl` queue file contain absolutely no AI predictions, confidence scores, or source dataset labels. The UI is completely blind.

## 12. Confirmation of Benchmark Status
✅ **CONFIRMED:** The benchmark remains **UNSEALED**. The 30 cases represent an engineering pilot only. No Phase 4B experiments have been run, no statistical significance has been claimed, and no annotations have been fabricated. 
