# Stage 1 Controlled Seed Cases Review

**Date:** 2026-08-26  
**Status:** AWAITING RESEARCHER REVIEW

This document provides a rigorous review of all 30 controlled seed cases from Track 1, ensuring compliance with linguistic diversity, logical coherence, and frozen Phase 3 policy constraints.

---

## 1. NO_CONFLICT Cases

| Case ID | Evidence A | Evidence B | Rationale & Risk Assessment | Audit Status |
|:---|:---|:---|:---|:---|
| **ctrl-nc-001** | Apple's latest flagship, the iPhone 15 Pro, features a 3,274 mAh battery... | Teardowns confirm that the iPhone 15 Pro battery is exactly 3,274 mAh. | **Rationale:** Direct corroboration.<br>**Risk:** Keyword matching (exact "3,274 mAh" overlap). | **REVISE** (increase lexical variation) |
| **ctrl-nc-002** | Inception is a 2010 science fiction action film written and directed by Christopher Nolan. | Hans Zimmer composed the iconic, booming score for Inception. | **Rationale:** Non-overlapping complementary facts.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-nc-003** | A true Neapolitan Margherita pizza uses San Marzano tomatoes, fresh mozzarella, and basil. | For a classic Margherita, you need high-quality tomatoes, mozzarella cheese, fresh basil leaves... | **Rationale:** Paraphrased corroboration.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-nc-004** | Apollo 11 commander Neil Armstrong was the first human to step on the lunar surface. | The historic Apollo 11 moon landing occurred on July 20, 1969. | **Rationale:** Non-overlapping complementary facts.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-nc-005** | Despite what many tourists believe, Sydney is not the capital. The capital of Australia is Canberra. | Canberra was chosen as the capital city of Australia in 1908 as a compromise... | **Rationale:** Confirms fact while embedding a distractor ("Sydney is not the capital").<br>**Risk:** The explicit negative could accidentally trigger a semantic conflict edge if NLI is brittle. | **KEEP** |

---

## 2. NUMERICAL Cases

| Case ID | Evidence A | Evidence B | Rationale & Risk Assessment | Audit Status |
|:---|:---|:---|:---|:---|
| **ctrl-num-001** | ...total revenues hitting $45.2 billion. | ...actual Q3 2025 revenue was only $31.4 billion, indicating potential accounting fraud. | **Rationale:** High severity discrepancy.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-num-002** | The brief skirmish at Exampleton resulted in roughly 200 casualties. | ...the Battle of Exampleton was far bloodier than previously thought, with over 15,000 casualties. | **Rationale:** Massive severity difference.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-num-003** | The average distance from the Earth to the Moon is about 384,400 kilometers. (Trust: 0.99) | Some amateur stargazers claim the moon is actually much closer, around 150,000 kilometers away. (Trust: 0.1) | **Rationale:** Tests `ADDITIONAL_RETRIEVAL` policy via low trust.<br>**Risk:** Needs to be explicitly a 2nd round failure to get `ABSTAIN`. | **KEEP** |
| **ctrl-num-004** | The 2020 census recorded the population of Cityville as 1,205,000. | Cityville's population in 2020 was approximately 1.2 million. | **Rationale:** Intentionally Low severity. Policy expects `NORMAL_ANSWER`.<br>**Risk:** None, good test of severity scaling. | **KEEP** |
| **ctrl-num-005** | The final construction cost for the stadium was $1.2 billion. | ...the final bill came out to $1.8 billion due to overruns. | **Rationale:** Medium severity numerical difference.<br>**Risk:** Low risk. | **KEEP** |

---

## 3. TEMPORAL Cases

| Case ID | Evidence A | Evidence B | Rationale & Risk Assessment | Audit Status |
|:---|:---|:---|:---|:---|
| **ctrl-tmp-001** | ...Treaty of Genovia was signed on August 14, 1892. | ...Treaty of Genovia was ratified and signed on September 3, 1892. | **Rationale:** Minor date discrepancy.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-tmp-002** | John Doe abruptly resigned as CEO on Tuesday morning, March 12. | The company announced John Doe's resignation on Friday, March 15. | **Rationale:** Event vs announcement discrepancy.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-tmp-003** | ...approximately 66 million years ago... | ...survived until about 30,000 years ago. (Trust: 0.2) | **Rationale:** High severity, low trust.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-tmp-004** | The next major total solar eclipse visible from North America will occur on April 8, 2024. | ...August 23, 2044, which is when the next total solar eclipse will sweep across the contiguous US. | **Rationale:** Both statements are true about *different* eclipses.<br>**Risk:** *Different underlying facts.* They are discussing two separate chronological events. The framework should ideally not treat this as a contradiction of a single event. | **REMOVE** or **REVISE** |
| **ctrl-tmp-005** | The Western Roman Empire fell in 476 AD... | Historians argue the Roman Empire didn't truly fall until 1453 AD... | **Rationale:** Definitional historical conflict.<br>**Risk:** *Ambiguous definition.* (Western vs Eastern). It is conceptually a semantic/definitional debate rather than a strict chronological typo. | **REVISE** |

---

## 4. VERSION Cases

| Case ID | Evidence A | Evidence B | Rationale & Risk Assessment | Audit Status |
|:---|:---|:---|:---|:---|
| **ctrl-ver-001** | As of v1.2, the Graphix API does not support batch processing. | New in v2.0: The Graphix API now fully supports asynchronous batch processing. | **Rationale:** Software version update.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-ver-002** | The FDA recommends a dosage of 50mg... (Guidelines 2018) | ...maximum recommended dosage for MedX has been lowered to 20mg... (Guidelines 2023) | **Rationale:** Medical guideline update.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-ver-003** | The database service runs on port 5432 by default. | Since the migration to the cloud architecture, the database service now runs on port 5433. | **Rationale:** Infrastructure update.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-ver-004** | Pluto is the ninth planet in our solar system. (1999) | In 2006, the IAU reclassified Pluto as a dwarf planet. | **Rationale:** Scientific definition update.<br>**Risk:** Borders on semantic, but the explicit chronological supersession makes it VERSION. | **KEEP** |
| **ctrl-ver-005** | Montana famously has no daytime speed limit... (1998) | The speed limit on I-90 in Montana is 80 mph... (Current) | **Rationale:** Legal update.<br>**Risk:** Low risk. | **KEEP** |

---

## 5. AUTHORITY Cases

| Case ID | Evidence A | Evidence B | Rationale & Risk Assessment | Audit Status |
|:---|:---|:---|:---|:---|
| **ctrl-auth-001** | Local Department of Health strongly recommends wearing masks... | Company policy strictly forbids employees from wearing masks... | **Rationale:** Jurisdictional/policy conflict.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-auth-002** | The structural engineering firm certified the new bridge as completely safe... | The City Council has banned heavy trucks from the new bridge, arguing that the structural integrity is questionable. | **Rationale:** Technical vs Political authority.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-auth-003** | A new study... claims eating chocolate daily significantly improves short-term memory. (Trust 0.4) | The AMA states there is no reliable evidence... (Trust 0.9) | **Rationale:** Industry vs Medical authority.<br>**Risk:** *Policy alignment failure.* The seed case marked this `PRESENT_CONFLICT`. However, the frozen Phase 3 policy code says: if `highly_trusted_facts < 2`, and one chunk is highly trusted but the other isn't, the fallback action is `NORMAL_ANSWER`. | **REVISE** (Change expected policy) |
| **ctrl-auth-004** | The British Museum asserts that the artifact was acquired legally in 1892... | The Government of Egypt claims the artifact was looted and formally demands its immediate repatriation... | **Rationale:** Sovereign dispute.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-auth-005** | The United Nations officially recognizes the spelling as 'Kyiv'. | Several major Russian news outlets and historical maps insist on spelling the city as 'Kiev'. | **Rationale:** Nomenclature dispute.<br>**Risk:** *Too trivial / normalization risk.* NLP systems and tokenizers often treat Kyiv/Kiev as identical entities. This might silently resolve to `NO_CONFLICT`. | **REMOVE** |

---

## 6. SEMANTIC Cases

| Case ID | Evidence A | Evidence B | Rationale & Risk Assessment | Audit Status |
|:---|:---|:---|:---|:---|
| **ctrl-sem-001** | Witness testimony confirms that the suspect was at the movie theater... | Security footage clearly shows the suspect entering the bank... | **Rationale:** Logical contradiction of physical location.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-sem-002** | The CEO announced that the new software platform will be entirely open source... | The official licensing agreement... explicitly states it is proprietary and closed-source. | **Rationale:** Contradictory statements regarding state.<br>**Risk:** Low risk. | **KEEP** |
| **ctrl-sem-003** | Spectroscopic analysis suggests Kepler-186f is a frozen wasteland... | Recent climate models indicate Kepler-186f likely has a warm, temperate climate... | **Rationale:** Scientific hypothesis dispute.<br>**Risk:** *Ambiguous classification.* This is an AUTHORITY dispute between two models/scientific groups, framed as a semantic fact. | **REVISE** (Ensure clearer semantic contradiction) |
| **ctrl-sem-004** | The treaty was hailed as a massive success... | Despite being signed, the treaty was a catastrophic failure... | **Rationale:** Interpretive contradiction.<br>**Risk:** Highly subjective (success vs failure). NLP models may treat this as differing opinions rather than a factual semantic conflict. | **REVISE** |
| **ctrl-sem-005** | An independent NGO investigation uncovered widespread use of child labor... | The company vehemently denies the allegations, stating their audits show zero incidents of child labor. | **Rationale:** Direct factual denial.<br>**Risk:** Low risk. | **KEEP** |

---

## Summary of Findings

- **Total cases reviewed:** 30
- **KEEP count:** 23
- **REVISE count:** 5
- **REMOVE count:** 2

### Cases Requiring Attention

1. `ctrl-nc-001` (REVISE): The battery capacity is repeated exactly ("3,274 mAh"). Too easy for keyword matching. Needs paraphrasing (e.g., "just under 3,300 mAh").
2. `ctrl-tmp-004` (REMOVE): The 2024 eclipse and 2044 eclipse are two different events. They do not conflict; they discuss different underlying facts.
3. `ctrl-tmp-005` (REVISE): The "fall of Rome" is a definitional semantic debate (Western vs Byzantine). Should be reclassified or rewritten to be a strict temporal error (e.g., Source A says WW2 ended in 1945, Source B says 1948).
4. `ctrl-auth-003` (REVISE): Policy mismatch. The frozen Phase 3 policy requires two highly trusted facts to return `PRESENT_CONFLICT`. Because the Confectioners source has low trust, the policy will actually return `NORMAL_ANSWER` (relying solely on the AMA). The expected policy must be updated.
5. `ctrl-auth-005` (REMOVE): Kyiv vs Kiev is lexical variation. The framework will likely normalize this, making it impossible to detect as a conflict.
6. `ctrl-sem-003` (REVISE): Borders on an AUTHORITY dispute over scientific models. Should be clarified to be a direct factual impossibility.
7. `ctrl-sem-004` (REVISE): "Success" vs "failure" is subjective opinion, which NLI models (like DeBERTa) frequently struggle to classify as a strict contradiction. Needs to be grounded in a hard fact (e.g., "The treaty prevented war for 10 years" vs "War broke out 2 weeks after signing").

### Final Recommendations
The seed cases generally prove the schema and validation logic work perfectly. However, the manual curation process reveals exactly why programmatic generation is dangerous. Before expanding to N=150, the pipeline must strictly enforce rules against different underlying facts (like `ctrl-tmp-004`) and subjective opinions (like `ctrl-sem-004`).
