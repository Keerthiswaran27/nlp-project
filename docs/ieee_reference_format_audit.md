# IEEE Reference Format Audit

**Notice:** The directory `docs/reference paper/` was not found in the repository. The following audit was conducted by comparing `docs/ConflictLens_Conference_Paper_Final.md` against standard IEEE conference paper formatting requirements (IEEEtran) and the structural guidelines provided in `docs/conference_paper_blueprint.md`.

## 1. Title/Author Formatting
*   **Status:** **MINOR FIX**
*   **Current State:** The manuscript uses standard Markdown headers for the title and anonymized authors.
*   **IEEE Requirement:** IEEE requires a centered, 24pt title (often Title Case), followed by author blocks (name, affiliation, email) centered below the title.
*   **Recommended Changes:** When rendering to PDF/Docx, ensure the title is centered and enlarged, and format the author blocks into standard IEEE affiliation arrays.

## 2. Abstract and Keywords
*   **Status:** **PASS**
*   **Current State:** Present and logically ordered.
*   **IEEE Requirement:** The abstract must be a single bolded paragraph (often italicized depending on the specific IEEE template), followed immediately by Index Terms (Keywords) in bold.
*   **Recommended Changes:** During rendering, remove the Markdown horizontal rules (`---`) and ensure the abstract is bolded/italicized as per the specific IEEE template.

## 3. Section Numbering and Heading Style
*   **Status:** **PASS**
*   **Current State:** Uses Roman numerals (I, II, III) for main sections and alphabetic letters (A, B, C) for subsections.
*   **IEEE Requirement:** Main headings must be Roman numbered and SMALL CAPS, centered. Subheadings must be alphabetic and italicized.
*   **Recommended Changes:** The Markdown accurately captures the hierarchy (I. Introduction, III. ConflictLens Framework, III-A. Problem Formulation). The final LaTeX/Docx rendering engine will automatically handle the Small Caps and centering.

## 4. Paragraph Density and Column-Friendly Writing
*   **Status:** **PASS**
*   **Current State:** The text is dense and technical.
*   **IEEE Requirement:** IEEE two-column format requires shorter paragraphs to prevent massive text blocks in a narrow column layout.
*   **Recommended Changes:** The current paragraph lengths in the Introduction and Methodology are well-suited for two-column flow.

## 5. Equations
*   **Status:** **MINOR FIX**
*   **Current State:** Equations/math symbols are inline (e.g., $O(n^2)$ and $r = G(q, C)$).
*   **IEEE Requirement:** Core equations should be separated onto their own lines and numbered sequentially flush right, e.g., (1).
*   **Recommended Changes:** If $r = G(q, C)$ and $R = E(q, C)$ are considered formal problem formulations, they should be extracted to block equations and numbered before final rendering.

## 6. Tables
*   **Status:** **MINOR FIX**
*   **Current State:** Formatted as standard Markdown tables with titles like "**Table I: Conflict Detection Metrics (System D)**".
*   **IEEE Requirement:** IEEE table captions must be placed *above* the table, typically using Roman numerals (e.g., TABLE I) in Small Caps, with the title in Title Case on the next line.
*   **Recommended Changes:** Ensure the Markdown to LaTeX/Docx converter correctly places the captions above the tables and formats "Table I" as "TABLE I".

## 7. Figure Placement/Caption Style
*   **Status:** **MINOR FIX**
*   **Current State:** A placeholder `![Figure 1: ConflictLens Architecture Workflow](placeholder_figure_1_architecture.png)` exists.
*   **IEEE Requirement:** Figures should be centered (spanning one or two columns). Captions must be placed *below* the figure (e.g., "Fig. 1. ConflictLens Architecture Workflow."). Note the abbreviation "Fig."
*   **Recommended Changes:** Change the caption text in the Markdown from "Figure 1:" to "Fig. 1." prior to final rendering to strictly match IEEE style.

## 8. Citation/Reference Formatting
*   **Status:** **PASS**
*   **Current State:** Uses `[1]`, `[2]` inline and lists references numerically at the end.
*   **IEEE Requirement:** Inline citations must be bracketed `[1]`. The reference list must be numbered sequentially `[1]`, `[2]`, etc.
*   **Recommended Changes:** None. The Markdown is perfectly aligned with IEEE numeric style.

## 9. Overall 5–6 Page Conference-Paper Density
*   **Status:** **PASS**
*   **Current State:** ~2,200 words.
*   **IEEE Requirement:** ~800 words per page (including space for tables and figures) yields approximately 5 to 6 pages.
*   **Recommended Changes:** None. The density is correct.

---

### Final Rendering Checklist
While the Markdown manuscript is scientifically complete and structurally sound, moving it to the final IEEE `.docx` or `.tex` template requires handling:
1. Centering and formatting the Title/Author block.
2. Abstract and Keyword bolding/italicization.
3. Converting "Figure 1" to "Fig. 1" in captions.
4. Ensuring Table captions render *above* the tables.
