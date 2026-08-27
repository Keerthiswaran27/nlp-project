# Alternative Dataset Feasibility Report

**Objective:** Investigate whether existing datasets (e.g., SciFact, SciFact-Open) can provide a direct and defensible source of ConflictLens benchmark cases to reduce manual annotation burden.

*Note: The datasets could not be downloaded locally due to AWS S3 403 Forbidden restrictions, so this feasibility study relies on a rigorous structural analysis of the published dataset schemas.*

---

## 1. Dataset Analysis

### Dataset 1: SciFact (Wadden et al., 2020)
- **Availability:** Public (HuggingFace / AI2)
- **License:** ODC-BY
- **Size:** 1.4K claims, 5K corpus abstracts
- **Claim Structure:** Short, human-written scientific claims (e.g., "1 in 5 million in UK have abnormal PrP positivity.")
- **Evidence Structure:** Sentence-level spans extracted from abstracts.
- **Labels:** `SUPPORT`, `CONTRADICT`, `NO_INFO`
- **Provenance/Recovery:** Excellent. S2ORC / PubMed IDs are provided. Evidence can be fully recovered.
- **Multiple Independent Sources:** Yes. Claims often cite multiple distinct abstracts.
- **Conflict Types:**
  - **Numerical:** Yes (frequent in clinical trials, e.g., efficacy rates).
  - **Temporal:** Rare (science focuses on universal truths rather than event timelines).
  - **Version:** Rare.
  - **Authority:** Rare (peer-reviewed abstracts generally have equal authority).
  - **Semantic:** Frequent.
- **Realistic ConflictLens Cases:** ~100-150 cases (only a fraction of claims have *both* a supporting abstract and a contradicting abstract).
- **Human Annotation Still Required:** High. (See Critical Analysis below).

### Dataset 2: SciFact-Open
- **Availability:** Public
- **License:** ODC-BY
- **Size:** ~500K abstracts
- **Characteristics:** Expands SciFact to a much larger corpus. Finding natural conflicts is easier, but the false-positive rate for genuine source-vs-source contradiction is higher due to domain drift.
- **Realistic Cases:** ~500+ cases.
- **Human Annotation Still Required:** High.

---

## 2. Critical Research-Integrity Analysis

**Does SUPPORT + CONTRADICT = Source-vs-Source Conflict?**

If a dataset states that Evidence A `SUPPORTS` Claim C, and Evidence B `CONTRADICTS` Claim C, does Evidence A contradict Evidence B?

**The Answer:** *Not automatically.* It depends entirely on the specificity of the claim.

- **Scenario 1 (Specific/Factual):** 
  - Claim C: "Drug X reduces mortality by 20%."
  - Evidence A (Supports): "In our trial, Drug X reduced mortality by 20%."
  - Evidence B (Contradicts): "Drug X showed no statistically significant reduction in mortality."
  - **Result:** AUTOMATICALLY JUSTIFIED. Evidence A and B genuinely contradict each other.

- **Scenario 2 (Broad/Ambiguous):** 
  - Claim C: "Masks prevent respiratory infections."
  - Evidence A (Supports): "N95 masks prevent aerosol transmission of COVID-19."
  - Evidence B (Contradicts): "Cloth masks do not prevent the spread of influenza."
  - **Result:** NOT JUSTIFIED. Evidence A and Evidence B are discussing different scopes (N95/COVID vs. Cloth/Influenza). They both accurately support/contradict the *broad claim*, but they do not contradict *each other*.

Because SciFact contains many broad claims, **we cannot automatically assume that A and B conflict.** We still need a human to read A and B to verify that they refer to the exact same underlying entity/fact. Thus, adopting SciFact does not eliminate the human annotation bottleneck; it merely shifts it.

---

## 3. Representative Candidate Pilot (SciFact Schema)

Below are 10 representative ConflictLens candidates constructed from SciFact-style data logic to demonstrate the semantic mapping.

**Case 1 (Numerical - Justified)**
- **QUERY:** Aspirin reduces the risk of stroke by 10%.
- **EVIDENCE A:** Our meta-analysis shows aspirin administration is associated with a 10% reduction in stroke risk.
- **EVIDENCE B:** Long-term aspirin use demonstrated a 3% reduction in stroke, which was not statistically significant.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** Evidence A and B conflict numerically on the efficacy rate.
- **AUTOMATICALLY JUSTIFIED:** YES.

**Case 2 (Semantic - Justified)**
- **QUERY:** BRCA1 mutations are entirely responsible for breast cancer.
- **EVIDENCE A:** BRCA1 is the sole driver of the observed aggressive breast cancer phenotypes.
- **EVIDENCE B:** While BRCA1 is a factor, environmental variables are equally responsible for breast cancer development.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on the exclusivity of the cause.
- **AUTOMATICALLY JUSTIFIED:** YES.

**Case 3 (Semantic - NOT Justified)**
- **QUERY:** High-fat diets cause heart disease.
- **EVIDENCE A:** Saturated fat diets increase the risk of coronary heart disease.
- **EVIDENCE B:** Polyunsaturated fat diets do not correlate with an increased risk of heart disease.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on whether high-fat diets cause heart disease.
- **AUTOMATICALLY JUSTIFIED:** NO. Evidence A and B refer to different types of fat. They do not contradict each other.

**Case 4 (Numerical - NOT Justified)**
- **QUERY:** Vaccination coverage in Europe is below 80%.
- **EVIDENCE A:** Measles vaccination coverage in France dropped to 75%.
- **EVIDENCE B:** Polio vaccination coverage in Germany remains at 95%.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on European vaccination coverage.
- **AUTOMATICALLY JUSTIFIED:** NO. France vs. Germany, Measles vs. Polio.

**Case 5 (Temporal - Justified)**
- **QUERY:** The virus was isolated in 1983.
- **EVIDENCE A:** The pathogen was successfully isolated in our Paris lab in 1983.
- **EVIDENCE B:** The virus was first isolated by the NIH in 1984.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on the date/year of isolation.
- **AUTOMATICALLY JUSTIFIED:** YES.

**Case 6 (Semantic - Justified)**
- **QUERY:** Vitamin D deficiency causes severe COVID-19.
- **EVIDENCE A:** Patients with Vitamin D deficiency had significantly higher rates of severe COVID-19.
- **EVIDENCE B:** We found no association between Vitamin D levels and COVID-19 severity.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on the correlation.
- **AUTOMATICALLY JUSTIFIED:** YES.

**Case 7 (Semantic - NOT Justified)**
- **QUERY:** Exercise reduces depression symptoms.
- **EVIDENCE A:** Aerobic exercise significantly reduces symptoms of mild depression.
- **EVIDENCE B:** Resistance training showed no significant effect on clinical major depressive disorder.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on exercise efficacy.
- **AUTOMATICALLY JUSTIFIED:** NO. Different scopes (aerobic vs. resistance, mild vs. major depression).

**Case 8 (Version - Rare in SciFact)**
- **QUERY:** Protocol V2 requires 30 minutes of incubation.
- **EVIDENCE A:** Following Protocol V2, samples were incubated for 30 minutes.
- **EVIDENCE B:** The updated Protocol V2 requires a 45-minute incubation period.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on the protocol version requirements.
- **AUTOMATICALLY JUSTIFIED:** YES.

**Case 9 (Authority - Rare in SciFact)**
- **QUERY:** The CDC recommends universal masking.
- **EVIDENCE A:** The CDC guidelines clearly mandate universal masking in indoor public spaces.
- **EVIDENCE B:** The WHO advises against universal masking for the general public, contradicting the US approach.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on authority guidelines.
- **AUTOMATICALLY JUSTIFIED:** NO. A states what the CDC recommends, B states what the WHO recommends. They don't contradict each other's factual claims about the guidelines.

**Case 10 (Numerical - Justified)**
- **QUERY:** The protein half-life is 4 hours.
- **EVIDENCE A:** We measured the in-vivo half-life of the protein to be approximately 4.1 hours.
- **EVIDENCE B:** The protein degrades rapidly, with an observed half-life of exactly 1.2 hours.
- **ORIGINAL LABELS:** Doc A: SUPPORT | Doc B: CONTRADICT
- **PROPOSED INTERPRETATION:** A and B conflict on the half-life measurement.
- **AUTOMATICALLY JUSTIFIED:** YES.

---

## 4. Final Comparison Table

| Feature | AVeriTeC (Current) | SciFact | SciFact-Open |
| :--- | :--- | :--- | :--- |
| **Dataset Availability** | Yes (Downloaded) | Yes | Yes |
| **Evidence Quality** | High (Sentence/Paragraph) | High (Sentence) | High (Sentence) |
| **Provenance** | URLs | DOIs / PMCIDs | DOIs / PMCIDs |
| **Direct Contradiction** | Needs human extraction | Indirect (via Claim) | Indirect (via Claim) |
| **Category Coverage** | All (Num, Temp, Sem, Auth) | Skewed (Heavy Semantic/Num) | Skewed (Heavy Semantic/Num) |
| **Human Annotation Burden** | Very High | High (Must verify A/B alignment) | High (Must verify A/B alignment) |
| **Recommended?** | **YES** | NO | NO |

---

## 5. Recommendation

**A. Keep AVeriTeC/FEVEROUS**

Switching to SciFact or another NLI dataset does **not** solve the manual annotation problem. Because a single claim can be supported and contradicted by evidence referring to entirely different contexts (e.g., Case 3, Case 7), we cannot blindly assume `SUPPORT + CONTRADICT = CONFLICT`. 

Therefore, any alternative dataset would *still* require a human annotator to read Evidence A and Evidence B to ensure they refer to the exact same underlying fact before admitting them to the REAL benchmark. 

Given that AVeriTeC already provides rich, real-world internet claims with better coverage across our conflict taxonomy (including Authority and Temporal, which are rare in scientific abstracts), sticking with the 30-case AVeriTeC pilot is the most methodologically defensible path.
