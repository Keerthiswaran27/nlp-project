# AVeriTeC Local Data Inspection Report
**Status**: HUMAN VERIFICATION PENDING

This report assesses the viability of the locally cloned `data/raw/averitec/` dataset for generating ConflictLens candidate cases.

## Dataset Audit
**1. Local files found**: 
   - `data/raw/averitec/data/train.json`
   - `data/raw/averitec/data/dev.json`
   - `data/raw/averitec/data/test.json`
**2. File formats and sizes**: Standard JSON format. `train.json` (~10MB), `dev.json` (~1.8MB), `test.json` (~923KB).
**3. Git LFS status**: Files are full data files, not Git LFS pointers.
**4. Actual schema**: Records are JSON objects containing `claim`, `label`, `claim_types`, `fact_checking_article`, and `questions` (which embeds `answers` including `answer` text and `source_url`).
**5. Record counts**: Estimated ~600-700 records in `dev.json`.
**6. Relevant fields**: `claim`, `questions[].answers[].answer` (evidence text), `questions[].answers[].source_url` (provenance), `label`.
**7. Evidence/provenance availability**: Yes, actual evidence text sentences and source URLs are preserved.
**8. Candidate-miner compatibility**: The existing `experiments/mine_conflict_candidates.py` originally expected a Hugging Face format. It was successfully adapted with a lightweight local JSON parser to extract the nested `questions` array while preserving provenance.

## Pilot Miner Execution (Small Sample)
**9. Number of records tested**: 100 (from `dev.json`)
**10. Number of candidates generated**: 101 (The dataset actually yielded 101 candidates that had $\ge 2$ evidence items).
**11. Candidate counts by proposed ConflictLens category**: 0
**12. UNDETERMINED count**: 101 (All defaulted to UNDETERMINED to prevent automated hallucination of the conflict taxonomy).

## 13. Representative Candidates

**Candidate ID: AV_local_2**
*   **Claim**: Due to Imran Khan's criticism of Macron's comments on Islam, French authorities cancelled the visas of 183 Pakistani citizens and deported 118 from the country.
*   **Evidence**: 
    1. "Macron described Islam as a religion 'in crisis' worldwide and vowed to present a bill in December..."
    2. "It is unfortunate that he has chosen to encourage Islamophobia by attacking Islam..."
    3. "They were tweeted by @PakConsulateFr, which is not Pakistani Consulate of France official Twitter account."
*   **Provenance**: aljazeera.com, twitter.com
*   **Source Label**: Refuted
*   **Proposed Conflict Type**: UNDETERMINED

**Candidate ID: AV_local_3**
*   **Claim**: UNESCO declared Nadar community as the most ancient race in the world.
*   **Evidence**:
    1. "Nadar (also referred as Nadan, Shanar) is a caste of Tamil Nadu & Kerala, South India..."
    2. "The San people of southern Africa, who have lived as hunter-gatherers for thousands of years, are likely to be the oldest population of humans on Earth..."
*   **Provenance**: familytreedna.com, independent.co.uk
*   **Source Label**: Refuted
*   **Proposed Conflict Type**: UNDETERMINED

**Candidate ID: AV_local_4**
*   **Claim**: Republican Matt Gaetz was part of a company that had to pay 75 million in hospice fraud. They stole from dying people.
*   **Evidence**:
    1. "Gaetz is the retired co-founder of VITAS Healthcare Corp..."
    2. "In 2004, VITAS was acquired by Roto Rooter's parent company Chemed for $400 million."
    3. "The lawsuit against the company was filed in 2013 — nine years after Don Gaetz sold the company..."
*   **Provenance**: erau.edu, celebritynetworth.com
*   **Source Label**: Refuted
*   **Proposed Conflict Type**: UNDETERMINED

## 14. Candidate Quality Assessment
The AVeriTeC data is of **high quality** for our purposes. It provides complex claims with multiple, diverse evidence items from real-world URLs. The evidence frequently presents a logical contradiction or factual mismatch (e.g., San people vs Nadar community as oldest race) which is highly relevant for Phase 4 human annotation.

## 15. Problems Encountered
*   The raw Hugging Face endpoint is blocked/inaccessible. The local data must be used.
*   The dataset focuses on "Claim Verification" rather than explicit "Document A vs Document B" conflict. Therefore, the candidates must be carefully manually mapped to the ConflictLens taxonomy (many cases may simply fall under `SEMANTIC` contradiction).

## 16. Recommended Next Step
Do not download FEVEROUS yet. Proceed with manual human verification of the current AVeriTeC `UNDETERMINED` candidates to confirm they can be robustly mapped to the ConflictLens taxonomy by independent annotators.
