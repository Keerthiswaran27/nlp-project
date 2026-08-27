# IEEE Reference Paper Comparison Audit

This audit evaluates the current manuscript (`docs/ConflictLens_Conference_Paper_Final.md`) against the structural and formatting conventions observed in the two provided IEEE reference papers (`6pages(conference paper).pdf` and `TheraRAG - A Mental Health Chatbot using Retrieval Augmented Generation.pdf`), as well as the initial `docs/conference_paper_blueprint.md`.

## 1. Title and Author Formatting
- **Reference Papers:** Centered, large font title. Author names, affiliations, and emails are stacked in centered columns below the title.
- **Current Manuscript:** Uses Markdown headers (`# Title`) and bolded anonymized placeholders. 
- **Status:** **PASS** (for Markdown). When rendering to PDF/LaTeX, the template engine will automatically enforce the centered, multi-column author block.

## 2. Abstract and Keywords
- **Reference Papers:** The abstract starts with the bolded and italicized run-in heading "*Abstract*—". Keywords are listed under the run-in heading "*Index Terms*—".
- **Current Manuscript:** Uses a Markdown `## Abstract` section and `**Keywords:**`.
- **Correction Needed (MINOR FIX):** Change `**Keywords:**` to `*Index Terms*—`. Remove the `## Abstract` header and instead start the abstract paragraph with `*Abstract*—`.

## 3. Section Numbering and Heading Style
- **Reference Papers:** Top-level headings are centered, Roman-numbered, and small-caps (e.g., "I. INTRODUCTION"). Secondary headings are left-aligned, alphabetical, and italicized (e.g., "*A. Problem Formulation*").
- **Current Manuscript:** Uses Markdown headers (e.g., `## I. Introduction`, `### A. Problem Formulation`).
- **Correction Needed (MINOR FIX):** Ensure the Markdown text accurately reflects the casing and italics to match IEEE style (e.g., `### *A. Problem Formulation*`). The Markdown to IEEE converter will handle the centering and small-caps for top-level headers.

## 4. Paragraph Density and Two-Column Conventions
- **Reference Papers:** Dense, highly structured paragraphs. Text is strictly formatted into a two-column layout.
- **Current Manuscript:** Paragraph density is excellent and perfectly suited for a two-column flow.
- **Status:** **PASS**.

## 5. Equations
- **Reference Papers:** Mathematical formulations and equations are placed on their own lines, centered, and sequentially numbered flush-right (e.g., `(1)`).
- **Current Manuscript:** Equations (e.g., $r = G(q, C)$) are inline.
- **Correction Needed (MINOR FIX):** Extract core mathematical formulations into dedicated, numbered block equations to match the visual rigor of the reference papers.

## 6. Tables
- **Reference Papers:** Captions are placed *above* the table. The label is formatted in Roman numerals and small caps (e.g., `TABLE I`), and the descriptive title is on the next line in title case.
- **Current Manuscript:** Uses `**Table I: Conflict Detection Metrics (System D)**`.
- **Correction Needed (MINOR FIX):** Reformat table captions to match exactly:
  ```markdown
  TABLE I
  CONFLICT DETECTION METRICS (SYSTEM D)
  ```

## 7. Figure Placement/Caption Style
- **Reference Papers:** Captions are placed *below* the figure. The label uses the abbreviation "Fig." (e.g., `Fig. 1.`).
- **Current Manuscript:** Uses `*Figure 1: ConflictLens Architecture Workflow (Placeholder)*`.
- **Correction Needed (MINOR FIX):** Change the caption to `Fig. 1. ConflictLens Architecture Workflow (Placeholder).`

## 8. Citation and Reference-List Formatting
- **Reference Papers:** Inline citations are bracketed numerals (e.g., `[1]`). The reference list is numbered, using standard IEEE abbreviation rules.
- **Current Manuscript:** Inline citations are bracketed numerals. The reference list is numbered.
- **Status:** **PASS**. The citation styling perfectly matches IEEE conventions.

## 9. Scientific Content Constraints
- **118 pristine cases:** Maintained exactly.
- **Detection F1 = 0.905, Precision = 0.848:** Maintained exactly.
- **System D Policy Accuracy = 22.9%:** Maintained exactly.
- **PRESENT_CONFLICT = 0/118:** Maintained exactly.
- **tau_severity = 0.00, tau_trust = 0.23:** Described strictly as Dev-calibrated, non-universal thresholds.
- **Trust Suppression Limitation:** Honestly and accurately documented.
- **Status:** **PASS**. All empirical results and scientific constraints have been impeccably preserved.

---

### Estimated Rendered Page Count
By adhering to these formatting tweaks and utilizing the expanded methodological details, the manuscript will render to an estimated **5–5.5 pages** in standard IEEE two-column format (which typically accommodates ~800 words per page). 

### Final Action Plan
Before final submission, the manuscript should be updated with the identified formatting corrections (Abstract/Index Terms styling, italicized subheadings, block equations, and strict IEEE Table/Figure caption formatting).
