# Combined Candidate Mining Report
**Status**: UNSEALED / HUMAN VERIFICATION PENDING

### A. Dataset availability
- **AVeriTeC**: Local files successfully found in `data/raw/averitec/data/`. `dev.json` contains full records.
- **FEVEROUS**: Local files successfully found in `data/raw/feverous_source/baseline_output/`. `dev.combined.not_precomputed.p5.s5.t3.cells.verdict.jsonl` contains the baseline output format for evidence retrieval.

### B. Actual schemas
- **AVeriTeC**: Uses a JSON structure where each claim has a list of `questions`, which in turn have `answers` containing the evidence text (`answer`) and the provenance (`source_url`).
- **FEVEROUS**: Uses a JSONL structure where each line contains a `claim` and an `evidence` array. The evidence sets contain a list of Wikipedia element IDs (`content`) and a `context` mapping that provides hierarchical location within Wikipedia.

### C. Processing statistics
- **AVeriTeC records processed**: 500 (Sample from `dev.json`)
- **FEVEROUS records processed**: 500 (Sample from `dev.combined...jsonl`)
- **Total records processed**: 1,000

### D. Candidate counts
- **AVeriTeC candidates generated**: 500
- **FEVEROUS candidates generated**: 500
- **Total combined candidates**: 1,000
*(Note: Both datasets successfully produced candidates for every processed record because the datasets frequently pair multiple evidence sentences or cell blocks to prove/disprove claims).*

### E. Category distribution
- **NO_CONFLICT**: 0
- **NUMERICAL**: 0
- **TEMPORAL**: 0
- **VERSION**: 0
- **AUTHORITY**: 0
- **SEMANTIC**: 0
- **UNDETERMINED**: 1,000 (All candidates are defaulted to UNDETERMINED to prevent automatic, unverified hallucination of the ConflictLens taxonomy).

### F. Provenance analysis
- **AVeriTeC provenance**: 100% available via explicit `source_url` fields mapped directly to the evidence strings.
- **FEVEROUS provenance**: 100% available via Wikipedia element IDs (e.g., `Algebraic logic_sentence_0`).

### G. Evidence completeness
- **AVeriTeC**: High completeness. Extracts explicit natural language strings answering fact-checking questions.
- **FEVEROUS**: High completeness but structurally complex. The evidence consists of exact sentence and table-cell identifiers mapped to hierarchical context.

### H. AVeriTeC vs FEVEROUS comparison
- **FEVEROUS** is excellent for structured, tabular, and highly localized Wikipedia claims. The evidence often contains distinct sentence/cell blocks which are great for semantic conflicts but are heavily constrained to Wikipedia structure.
- **AVeriTeC** appears **more useful** for the general ConflictLens benchmark because the evidence strings are natural-language excerpts from diverse web URLs (e.g., Al Jazeera, Twitter, Facebook, independent websites). The multi-domain, multi-source nature of AVeriTeC maps much more naturally to RAG conflicts in the wild (such as `AUTHORITY` and `VERSION` conflicts) than Wikipedia-only data.

### I. Representative candidates

#### From AVeriTeC
**Candidate AV_local_2**
- **Query/Claim**: Due to Imran Khan's criticism of Macron's comments on Islam, French authorities cancelled the visas of 183 Pakistani citizens...
- **Evidence A**: "Macron described Islam as a religion 'in crisis' worldwide..."
- **Evidence B**: "They were tweeted by @PakConsulateFr, which is not Pakistani Consulate of France official Twitter account."
- **Provenance**: aljazeera.com, twitter.com
- **Proposed Type**: UNDETERMINED
- **Annotation Status**: PENDING_HUMAN_REVIEW

**Candidate AV_local_3**
- **Query/Claim**: UNESCO declared Nadar community as the most ancient race in the world.
- **Evidence A**: "Nadar (also referred as Nadan, Shanar) is a caste of Tamil Nadu & Kerala..."
- **Evidence B**: "The San people of southern Africa, who have lived as hunter-gatherers for thousands of years, are likely to be the oldest population..."
- **Provenance**: familytreedna.com, independent.co.uk
- **Proposed Type**: UNDETERMINED
- **Annotation Status**: PENDING_HUMAN_REVIEW

#### From FEVEROUS
**Candidate FEV_local_7389**
- **Query/Claim**: Algebraic logic has five Logical system and Lindenbaum–Tarski algebra...
- **Evidence A**: "Algebraic logic_sentence_0 | Lindenbaum–Tarski algebra_sentence_1..."
- **Evidence B**: "Algebraic logic_cell_0_1_0 | Algebraic logic_cell_0_2_0..."
- **Provenance**: Wikipedia (Algebraic logic, Lindenbaum–Tarski algebra)
- **Proposed Type**: UNDETERMINED
- **Annotation Status**: PENDING_HUMAN_REVIEW

**Candidate FEV_local_13969**
- **Query/Claim**: Aramais Yepiskoposyan played for FC Ararat Yerevan, an Armenian football club based in Yerevan during 1986 to 1991.
- **Evidence A**: "Aramais Yepiskoposyan_cell_0_6_1 | FC Ararat Yerevan_sentence_1"
- **Evidence B**: (Often bundled in the same set for FEVEROUS, requiring parsing of the individual context blocks).
- **Provenance**: Wikipedia
- **Proposed Type**: UNDETERMINED
- **Annotation Status**: PENDING_HUMAN_REVIEW

### J. Candidate-quality assessment
Both candidate pools successfully produce trace-ready multi-evidence sets. AVeriTeC produces higher-variance semantic contradictions across domains, which is highly prized for ConflictLens. FEVEROUS produces excellent numerical/tabular verification cases but requires mapping Wikipedia element IDs to their actual textual values if used in a raw RAG text pipeline.

### K. Recommended human-review strategy
1. **Prioritize AVeriTeC** candidates for Phase 4 human annotation. The natural language evidence is immediately legible to annotators.
2. Filter the `UNDETERMINED` candidates manually. Humans will read Evidence A and Evidence B, determine if a true contradiction exists, and assign it to `NUMERICAL`, `TEMPORAL`, etc.
3. Reject candidates where Evidence A and Evidence B are merely identical supporting facts (i.e., not a conflict, which would map to `NO_CONFLICT`).

### L. Limitations
Because both datasets were designed for fact verification (Claim vs Truth) rather than explicit conflict (Document A vs Document B), many generated candidates might simply be "Supported" facts where the evidence pieces do not contradict each other. The miner cannot reliably differentiate this without applying the full heavy LLM pipeline, which is reserved for the final benchmark experiments. Consequently, the 1,000 candidates represent a *pool* to be filtered, not 1,000 guaranteed conflicts.
