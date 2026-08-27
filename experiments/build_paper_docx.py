"""
ConflictLens Conference Paper DOCX Generator
Generates a genuine IEEE-style two-column Word document.

IMPORTANT: This script does NOT fabricate experimental results.
All placeholder values are clearly marked [TBD — REAL BENCHMARK].
"""

import os
import sys
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ── Paths ────────────────────────────────────────────────────────────────────
# Script lives in experiments/; resolve repo root one level up
_HERE   = os.path.dirname(os.path.abspath(__file__))
BASE    = os.path.dirname(_HERE)           # repo root
DOCS    = os.path.join(BASE, "docs")
FIGS    = os.path.join(DOCS, "paper_figures")
OUT     = os.path.join(DOCS, "ConflictLens_Conference_Paper_Draft_v1.docx")
FIG1    = os.path.join(FIGS, "figure1_architecture.jpg")
FIG2    = os.path.join(FIGS, "figure2_systems_policy.jpg")
os.makedirs(DOCS, exist_ok=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def set_col_count(section, cols=2, space=None):
    """Set the number of columns for a section via raw XML."""
    sectPr = section._sectPr
    cols_el = sectPr.find(qn('w:cols'))
    if cols_el is None:
        cols_el = OxmlElement('w:cols')
        sectPr.append(cols_el)
    cols_el.set(qn('w:num'), str(cols))
    if space:
        cols_el.set(qn('w:space'), str(space))  # space in twentieths of a point
    cols_el.set(qn('w:equalWidth'), '1')


def page_margins(section, top=1.0, bottom=1.0, left=0.75, right=0.75):
    pgMar = section._sectPr.find(qn('w:pgMar'))
    if pgMar is None:
        pgMar = OxmlElement('w:pgMar')
        section._sectPr.append(pgMar)
    def inch_to_twip(v): return str(int(v * 1440))
    pgMar.set(qn('w:top'), inch_to_twip(top))
    pgMar.set(qn('w:bottom'), inch_to_twip(bottom))
    pgMar.set(qn('w:left'), inch_to_twip(left))
    pgMar.set(qn('w:right'), inch_to_twip(right))


def add_para(doc, text="", style="Normal", bold=False, italic=False,
             size=9, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             space_before=0, space_after=2, color=None):
    p = doc.add_paragraph(style=style)
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after  = Pt(space_after)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if text:
        run = p.add_run(text)
        run.bold   = bold
        run.italic = italic
        run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor(*color)
    return p


def add_heading(doc, text, level=1, size=10, small_caps=False, space_before=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(size)
    if small_caps:
        run.font.small_caps = True
    return p


def add_figure(doc, path, caption, width=3.0):
    if not os.path.exists(path):
        add_para(doc, f"[FIGURE NOT FOUND: {os.path.basename(path)}]",
                 italic=True, size=8)
        add_para(doc, caption, italic=True, size=8,
                 align=WD_ALIGN_PARAGRAPH.CENTER)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Inches(width))
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(1)
    cap.paragraph_format.space_after  = Pt(4)
    for run in cap.runs:
        run.font.size = Pt(7.5)
        run.italic = True


def add_table_row(table, cells, bold_first=False, shaded=False, size=8):
    row = table.add_row()
    for i, (cell, text) in enumerate(zip(row.cells, cells)):
        cell.text = text
        for para in cell.paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.space_before = Pt(1)
            para.paragraph_format.space_after  = Pt(1)
            for run in para.runs:
                run.font.size = Pt(size)
                if i == 0 and bold_first:
                    run.bold = True
    return row


def add_reference(doc, tag, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(1)
    p.paragraph_format.left_indent  = Inches(0.2)
    p.paragraph_format.first_line_indent = Inches(-0.2)
    run = p.add_run(f"{tag} ")
    run.bold = True
    run.font.size = Pt(7.5)
    run2 = p.add_run(text)
    run2.font.size = Pt(7.5)


# ── Build Document ────────────────────────────────────────────────────────────
def build_paper():
    doc = Document()

    # Default font
    doc.styles['Normal'].font.name = 'Times New Roman'
    doc.styles['Normal'].font.size = Pt(9)

    # ── PAGE SETUP ──────────────────────────────────────────────────────────
    section = doc.sections[0]
    section.page_width  = Inches(8.5)
    section.page_height = Inches(11)
    page_margins(section, top=0.9, bottom=0.9, left=0.65, right=0.65)

    # Title block — single column
    # (columns are set AFTER the title block via a section break)

    # ── TITLE ────────────────────────────────────────────────────────────────
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after  = Pt(4)
    tr = title_p.add_run(
        "ConflictLens: A Conflict-Aware Retrieval-Augmented Generation\n"
        "Framework with Adaptive Response Policy"
    )
    tr.bold = True
    tr.font.size = Pt(14)

    # Authors
    auth = doc.add_paragraph()
    auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    auth.paragraph_format.space_after = Pt(1)
    r = auth.add_run("[Authors — Anonymized for Blind Review]")
    r.font.size = Pt(10)
    r.italic = True

    inst = doc.add_paragraph()
    inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    inst.paragraph_format.space_after = Pt(6)
    r2 = inst.add_run("[Institution — Anonymized for Blind Review]")
    r2.font.size = Pt(9)
    r2.italic = True

    # Separator line
    sep = doc.add_paragraph()
    sep.paragraph_format.space_after = Pt(3)
    hr = sep.add_run("─" * 90)
    hr.font.size = Pt(6)

    # ── ABSTRACT (single col, then switch to 2-col) ──────────────────────────
    abs_head = doc.add_paragraph()
    abs_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    abs_head.paragraph_format.space_after = Pt(2)
    r = abs_head.add_run("Abstract")
    r.bold = True
    r.font.size = Pt(9)

    abstract_text = (
        "Retrieval-Augmented Generation (RAG) systems condition language model responses on retrieved "
        "evidence, reducing unsupported hallucinations. However, conventional retrievers optimize for "
        "semantic relevance, not factual consistency, and may surface contradictory evidence without "
        "any mechanism to detect or resolve the disagreement. We present ConflictLens, a conflict-aware "
        "RAG framework that detects, characterizes, and responds adaptively to evidence conflicts prior "
        "to generation. ConflictLens introduces a Conflict Intelligence Engine that extracts structured "
        "(Entity, Attribute, Value) triples, normalizes and canonically blocks facts to bound NLI "
        "inference cost (O(b\u00b2) within blocks rather than O(n\u00b2) all-pairs), and applies five "
        "specialized detectors covering Numerical, Temporal, Version, Authority, and Semantic (DeBERTa-v3 NLI) "
        "disagreements. Conflicts are organized into a graph, clustered by a Deterministic Correlation "
        "Clustering algorithm, and assessed for severity and source trust. A deterministic Adaptive "
        "Response Policy selects among four strategies\u2014NORMAL_ANSWER, PRESENT_CONFLICT, "
        "ADDITIONAL_RETRIEVAL, or ABSTAIN_OR_UNCERTAIN\u2014based on calibrated thresholds. We "
        "describe a controlled four-system ablation experiment comparing ConflictLens against Standard RAG. "
        "The benchmark, mined from 1,000 AVeriTeC and FEVEROUS candidates and screened to 350 cases, "
        "is pending final human validation. [FINAL EMPIRICAL RESULT SENTENCE TO BE INSERTED AFTER PHASE 4]"
    )
    abs_p = doc.add_paragraph(abstract_text)
    abs_p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    abs_p.paragraph_format.left_indent  = Inches(0.4)
    abs_p.paragraph_format.right_indent = Inches(0.4)
    abs_p.paragraph_format.space_after  = Pt(2)
    for run in abs_p.runs: run.font.size = Pt(8.5)

    kw = doc.add_paragraph()
    kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    kw.paragraph_format.left_indent  = Inches(0.4)
    kw.paragraph_format.right_indent = Inches(0.4)
    kw.paragraph_format.space_after  = Pt(6)
    r = kw.add_run("Keywords: ")
    r.bold = True; r.font.size = Pt(8.5)
    r2 = kw.add_run(
        "Retrieval-Augmented Generation, Knowledge Conflicts, Natural Language Inference, "
        "Conflict Detection, Adaptive Response Policy, Evidence Reliability."
    )
    r2.font.size = Pt(8.5)

    # ── INSERT SECTION BREAK → 2 COLUMNS ─────────────────────────────────────
    new_section = doc.add_section(WD_SECTION.CONTINUOUS)
    page_margins(new_section, top=0.9, bottom=0.9, left=0.65, right=0.65)
    set_col_count(new_section, cols=2, space=720)  # 720 twips = 0.5 inch gap

    # ── I. INTRODUCTION ───────────────────────────────────────────────────────
    add_heading(doc, "I.  INTRODUCTION", size=9, small_caps=False, space_before=4)

    add_para(doc, (
        "Retrieval-Augmented Generation has become a dominant paradigm for grounding language model "
        "outputs in externally retrieved evidence [1, 2]. By conditioning generation on retrieved "
        "passages, RAG systems substantially reduce unsupported hallucinations. However, this benefit "
        "rests on an implicit assumption frequently violated in practice: that retrieved evidence is "
        "mutually consistent."
    ), size=9)

    add_para(doc, (
        "In real information environments, multiple passages may report conflicting numerical values, "
        "assign different dates to the same event, or make contradictory factual claims. When a "
        "conventional RAG system encounters such evidence, it has no mechanism to detect the "
        "disagreement, assess its severity, or adapt accordingly. The generator may silently arbitrate "
        "between competing accounts or hallucinate a resolution supported by neither source."
    ), size=9)

    add_para(doc, (
        "Prior work has addressed hallucination mitigation [3], source attribution [4], and uncertainty "
        "quantification [5], but no integrated framework simultaneously (i) detects multi-modal "
        "conflicts, (ii) estimates trust-weighted severity, and (iii) maps these to an actionable "
        "response strategy. ConflictLens fills this gap."
    ), size=9)

    add_para(doc, "This paper makes five contributions:", size=9)
    for item in [
        "1) A provenance-aware ephemeral RAG foundation (Phase 1) ensuring sterile, reproducible retrieval.",
        "2) A Conflict Intelligence Engine (Phase 2) with structured fact extraction, normalization, "
           "canonical blocking, five conflict detectors (including DeBERTa-v3 NLI), conflict graph "
           "clustering, and severity/trust estimation.",
        "3) A deterministic Adaptive Response Policy (Phase 3) mapping severity and trust to four "
           "response strategies: NORMAL_ANSWER, PRESENT_CONFLICT, ADDITIONAL_RETRIEVAL (K+1\u22122K), "
           "and ABSTAIN_OR_UNCERTAIN.",
        "4) A controlled four-system ablation design (A\u2013D) isolating each component's contribution.",
        "5) A benchmark construction methodology with heuristic screening, AI-assisted annotation, "
           "and stratified human validation."
    ]:
        p = doc.add_paragraph(item, style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        for run in p.runs: run.font.size = Pt(9)

    # ── II. RELATED WORK ──────────────────────────────────────────────────────
    add_heading(doc, "II.  RELATED WORK", size=9, space_before=5)

    add_para(doc, (
        "Lewis et al. [1] introduced RAG for open-domain QA; subsequent work extended it to multi-hop "
        "reasoning [6], long-form generation [7], and dialogue [3]. A persistent limitation is that "
        "retrieval is optimized for query similarity, not inter-document factual consistency."
    ), size=9)

    add_para(doc, (
        "Work on faithfulness [8, 9] verifies whether generated claims are entailed by retrieved "
        "sources, but does not address conflicts between sources. Longpre et al. [10] showed models "
        "prefer in-context evidence over parametric memory under conflict; Xie et al. [11] demonstrated "
        "LLMs can be systematically misled by retrieved passages. Neither provides a conflict-resolution "
        "response mechanism."
    ), size=9)

    add_para(doc, (
        "NLI models have been applied to factual consistency checking [12, 13]. DeBERTa-v3 [14] "
        "provides strong cross-encoder NLI probabilities at tractable cost. Kadavath et al. [5] "
        "demonstrated LLM self-calibration; ConflictLens instead grounds uncertainty in externally "
        "computed conflict severity and source trust, independent of the generator\u2019s self-report."
    ), size=9)

    # ── III. CONFLICTLENS FRAMEWORK ───────────────────────────────────────────
    add_heading(doc, "III.  CONFLICTLENS FRAMEWORK", size=9, space_before=5)
    add_para(doc, "Figure 1 illustrates the complete data flow.", size=9, space_after=2)

    # Figure 1
    add_figure(doc, FIG1,
               "Fig. 1. ConflictLens architecture: query \u2192 retrieval \u2192 Conflict Intelligence "
               "Engine (extraction, normalization, blocking, 5 detectors, graph, severity/trust) \u2192 "
               "Adaptive Response Policy \u2192 generation.",
               width=3.15)

    add_heading(doc, "A.  Problem Formulation", size=9, space_before=3)
    add_para(doc, (
        "Let q be a query and C = {c\u2081,\u2026,c\u2096} be top-k retrieved chunks, each carrying "
        "provenance metadata (document ID, source, retrieval rank, score). Standard RAG produces "
        "r = G(q, C). ConflictLens applies the Conflict Intelligence Engine \u2130 to produce a "
        "structured ConflictReport \u211b = \u2130(q, C), then policy \u03c0 selects action "
        "a = \u03c0(\u211b). The final response is generated with conflict-aware prompt conditioning."
    ), size=9)

    add_heading(doc, "B.  Retrieval Foundation (Phase 1)", size=9, space_before=3)
    add_para(doc, (
        "Documents (PDF/TXT) are loaded and split by a configurable chunker preserving page- and "
        "source-level provenance in each RetrievedChunk. Chunks are embedded with all-MiniLM-L6-v2 "
        "(SentenceTransformers) and indexed in an ephemeral ChromaDB instance per case, guaranteeing "
        "no cross-case leakage. Every configuration parameter is externalized to YAML."
    ), size=9)

    add_heading(doc, "C.  Conflict Intelligence Engine (Phase 2)", size=9, space_before=3)
    add_para(doc, (
        "Fact Extraction. GPT-4o-mini extracts (Entity, Attribute, Value) triples from each chunk "
        "under a strict JSON schema (prompt v1.0). Responses are MD5-cached to prevent redundant "
        "API calls. The extractor preserves source wording without conflict judgment."
    ), size=9)
    add_para(doc, (
        "Normalization. Numeric strings are standardized to float representations; dates to ISO "
        "format; entity mentions to lowercase. This prevents lexicographic variation from masking "
        "genuine disagreements."
    ), size=9)
    add_para(doc, (
        "Canonical Blocking. Facts are grouped by (Entity, Attribute) key. Only within-block pairs "
        "are compared, reducing NLI calls from O(n\u00b2) to O(b\u00b2) where b \u226a n."
    ), size=9)
    add_para(doc, (
        "Conflict Detectors. Five specialized detectors operate on within-block candidate pairs: "
        "(1) NumericalDetector \u2014 relative difference as detection_score \u2208 [0,1]; "
        "(2) TemporalDetector \u2014 date/time disagreements, returning EXPLAINED_BY for temporal "
        "evolution; (3) VersionDetector \u2014 explicit version markers; (4) AuthorityDetector "
        "\u2014 source-authority metadata disagreements; returns UNKNOWN if metadata absent to prevent "
        "fabricated authority inferences; (5) SemanticDetector \u2014 cross-encoder/nli-deberta-v3-small "
        "Contradiction/Entailment probabilities."
    ), size=9)

    add_heading(doc, "D.  Trust and Severity Estimation", size=9, space_before=3)
    add_para(doc, (
        "Conflict edges assemble into a ConflictGraph. DeterministicCorrelationClustering (greedy "
        "pivot) groups edges into ConflictGroups without assuming transitivity of contradiction. "
        "SeverityEstimator computes a [0,1] score as a sigmoid-transformed linear combination of "
        "maximum detection_score and number of conflicting sources. TrustEstimator models "
        "P(correct | features) via logistic regression over retrieval score, source rank, corroboration "
        "count, and contradiction density. Both are heuristic estimates; parameters remain isolated from "
        "the held-out evaluation set. EvidenceRanker orders facts by trust."
    ), size=9)

    add_heading(doc, "E.  Adaptive Response Policy (Phase 3)", size=9, space_before=3)
    add_para(doc, (
        "The AdaptiveResponsePolicy accepts the ConflictReport and calibrated thresholds "
        "\u03c4\u209b\u2091\u1d65 and \u03c4\u209c\u1d63\u1d64\u209c\u209b\u209c, frozen on "
        "the development set (Fig. 2, left). Decision logic:"
    ), size=9)

    for item in [
        "No conflict groups \u2192 NORMAL_ANSWER.",
        "max_severity < \u03c4\u209b\u2091\u1d65 \u2192 NORMAL_ANSWER (low-severity).",
        "max_severity \u2265 \u03c4\u209b\u2091\u1d65 AND \u22652 highly-trusted facts \u2192 PRESENT_CONFLICT.",
        "max_severity \u2265 \u03c4\u209b\u2091\u1d65 AND max_trust < \u03c4\u209c\u1d63\u1d64\u209c\u209b\u209c "
        "(round 1) \u2192 ADDITIONAL_RETRIEVAL: re-retrieve K+1\u22122K, merge, re-analyse.",
        "Second-round still low trust \u2192 ABSTAIN_OR_UNCERTAIN.",
    ]:
        p = doc.add_paragraph(item, style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        for run in p.runs: run.font.size = Pt(8.5)

    add_para(doc, (
        "The PromptBuilder constructs an action-appropriate generation prompt. PRESENT_CONFLICT "
        "instructs GPT-4o-mini to explicitly acknowledge the disagreement; ABSTAIN_OR_UNCERTAIN "
        "instructs appropriate hedging."
    ), size=9)

    # Figure 2
    add_figure(doc, FIG2,
               "Fig. 2. Left: Adaptive Policy decision flowchart (policy.py). Right: Four ablation "
               "systems A\u2013D sharing identical retrieved evidence and generation parameters.",
               width=3.15)

    # ── IV. EXPERIMENTAL METHODOLOGY ─────────────────────────────────────────
    add_heading(doc, "IV.  EXPERIMENTAL METHODOLOGY", size=9, space_before=5)

    add_heading(doc, "A.  Research Questions", size=9, space_before=3)
    for rq in [
        "RQ1: Does conflict-aware response improve factual correctness, faithfulness, and unsupported-claim rate vs. Standard RAG?",
        "RQ2: Does the adaptive policy select appropriate response strategies?",
        "RQ3: Does PRESENT_CONFLICT reduce overconfident single-source assertions?",
        "RQ4: What are the latency, token, and cost trade-offs?",
    ]:
        p = doc.add_paragraph(rq, style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        for run in p.runs: run.font.size = Pt(9)

    add_heading(doc, "B.  Benchmark Construction", size=9, space_before=3)
    add_para(doc, (
        "The benchmark uses a hybrid strategy: REAL cases from public fact-checking datasets and "
        "CONTROLLED cases with guaranteed conflict topologies, tagged distinctly. Candidate mining "
        "drew 1,000 records from AVeriTeC [15] (500) and FEVEROUS [16] (500). Heuristic screening "
        "applied evidence recoverability, minimum evidence count (\u22652 substantive pieces), "
        "Jaccard similarity (< 0.8), and duplicate removal, yielding 350 cases (165 REVIEW_WORTHY "
        "+ 185 AMBIGUOUS). All 500 FEVEROUS candidates were excluded: FEVEROUS baseline output "
        "contains Wikipedia element identifiers rather than recovered text, rendering them "
        "irrecoverable without the FEVEROUS SQLite database."
    ), size=9)

    add_para(doc, (
        "A 350-case AI preliminary annotation (annotation_source = AI_PRELIMINARY_REVIEW) has been "
        "completed. A stratified 50-case human validation subset is staged. Human validation \u2014 "
        "two independent annotators blind to AI predictions and source-dataset labels \u2014 is "
        "pending. Cohen\u2019s \u03ba will be calculated for conflict_exists, conflict_type, "
        "expected_policy_action, and severity. Disagreements will be adjudicated by a third annotator. "
        "The final benchmark size is determined by defensible cases, subject to formal power analysis. "
        "Target: \u223c375 cases (75 Dev + 300 Test)."
    ), size=9)

    # Table I
    add_heading(doc, "TABLE I \u2014 Candidate Pipeline Status", size=8.5, space_before=4)
    tbl1 = doc.add_table(rows=1, cols=3)
    tbl1.style = 'Table Grid'
    tbl1.autofit = False
    hdr = tbl1.rows[0].cells
    for cell, txt in zip(hdr, ["Stage", "Count", "Status"]):
        cell.text = txt
        for run in cell.paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(8)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    rows = [
        ("Mined candidates", "1,000", "AVeriTeC (500) + FEVEROUS (500)"),
        ("After screening", "350", "165 REVIEW_WORTHY + 185 AMBIGUOUS"),
        ("FEVEROUS rejected", "500", "Evidence text irrecoverable"),
        ("AI preliminary annotation", "350", "annotation_source = AI_PRELIMINARY_REVIEW"),
        ("Human validation subset", "50", "Stratified; pending annotation"),
        ("Final benchmark", "[TBD]", "Sealed after human adjudication"),
    ]
    for (a, b, c) in rows:
        r = tbl1.add_row().cells
        for cell, txt in zip(r, [a, b, c]):
            cell.text = txt
            for run in cell.paragraphs[0].runs: run.font.size = Pt(7.5)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER if cell != r[0] else WD_ALIGN_PARAGRAPH.LEFT

    add_heading(doc, "C.  Experimental Systems", size=9, space_before=4)
    # Table II
    add_heading(doc, "TABLE II \u2014 Ablation Systems", size=8.5, space_before=2)
    tbl2 = doc.add_table(rows=1, cols=3)
    tbl2.style = 'Table Grid'
    hdr2 = tbl2.rows[0].cells
    for cell, txt in zip(hdr2, ["System", "Label", "Key Difference"]):
        cell.text = txt
        for run in cell.paragraphs[0].runs: run.bold = True; run.font.size = Pt(8)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row_data in [
        ("A", "Standard RAG", "No conflict analysis"),
        ("B", "No Adaptive Policy", "Phase 2 analysis; forced NORMAL_ANSWER"),
        ("C", "No Additional Retrieval", "Full policy; ABSTAIN instead of AR"),
        ("D", "Full Adaptive Policy", "Complete pipeline incl. 2nd-round retrieval"),
    ]:
        r = tbl2.add_row().cells
        for cell, txt in zip(r, row_data):
            cell.text = txt
            for run in cell.paragraphs[0].runs: run.font.size = Pt(7.5)

    add_para(doc, (
        "All systems share identical initial retrieved evidence and generation parameters: GPT-4o-mini, "
        "Temperature=0.0, Top-p=1.0, MaxTokens=500. This paired design enables McNemar\u2019s and "
        "Wilcoxon tests on the same cases."
    ), size=9)

    add_heading(doc, "D.  Evaluation Metrics", size=9, space_before=3)
    add_para(doc, (
        "Five qualitative metrics are assessed by LLM-as-a-Judge (stronger model, system-name-blind, "
        "anonymized): (1) Factual Correctness, (2) Evidence Faithfulness, (3) Unsupported-Claim Rate, "
        "(4) Conflict Acknowledgment, (5) Appropriate Uncertainty. Telemetry: latency, input/output "
        "tokens, estimated API cost per system. A 20%-stratified (60-case) human validation "
        "verifies Judge alignment."
    ), size=9)

    add_heading(doc, "E.  Statistical Analysis", size=9, space_before=3)
    add_para(doc, (
        "Binary paired outcomes: McNemar\u2019s test (System A vs. D primary). Ordinal outcomes: "
        "Wilcoxon signed-rank. Multiple comparisons: Holm-Bonferroni correction. Reported: effect "
        "size (Cohen\u2019s d or odds ratio), 95% CI, corrected p-value. Thresholds \u03c4\u209b\u2091\u1d65 "
        "and \u03c4\u209c\u1d63\u1d64\u209c\u209b\u209c frozen on the 75-case development set "
        "in config/thresholds.json before any held-out evaluation."
    ), size=9)

    # ── V. RESULTS AND DISCUSSION ─────────────────────────────────────────────
    add_heading(doc, "V.  RESULTS AND DISCUSSION", size=9, space_before=5)
    add_para(doc, (
        "This section will be completed upon sealed benchmark evaluation and held-out test execution "
        "(Phase 4B). The structure is provided so that Phase 4 values can be inserted without "
        "restructuring the manuscript."
    ), size=9, italic=True)

    add_heading(doc, "A.  Benchmark Composition (RQ1 Context)", size=9, space_before=3)
    # Table III shell
    add_heading(doc, "TABLE III \u2014 Benchmark Composition (Target; TBD)", size=8.5, space_before=2)
    tbl3 = doc.add_table(rows=1, cols=6)
    tbl3.style = 'Table Grid'
    hdr3 = tbl3.rows[0].cells
    for cell, txt in zip(hdr3, ["Type", "REAL", "CTRL", "Dev", "Test", "Total"]):
        cell.text = txt
        for run in cell.paragraphs[0].runs: run.bold = True; run.font.size = Pt(7.5)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for ctype in ["NO_CONFLICT", "NUMERICAL", "TEMPORAL", "VERSION", "AUTHORITY", "SEMANTIC", "Total"]:
        r = tbl3.add_row().cells
        bold = (ctype == "Total")
        for cell, txt in zip(r, [ctype, "[TBD]", "[TBD]", "[TBD]", "[TBD]", "[TBD]"]):
            cell.text = txt
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(7.5)
                run.bold = bold

    add_para(doc, (
        "Inter-annotator agreement: conflict_exists \u03ba = [TBD \u2014 REAL BENCHMARK], "
        "conflict_type \u03ba = [TBD], expected_policy_action \u03ba = [TBD]."
    ), size=9, italic=True)

    add_heading(doc, "B.  Main Performance (RQ1)", size=9, space_before=3)
    add_heading(doc, "TABLE IV \u2014 End-to-End Performance (Test Set; TBD)", size=8.5, space_before=2)
    tbl4 = doc.add_table(rows=1, cols=6)
    tbl4.style = 'Table Grid'
    hdr4 = tbl4.rows[0].cells
    for cell, txt in zip(hdr4, ["System", "Correct.", "Faith.", "Unsupp.", "Conf.Ack.", "Abst."]):
        cell.text = txt
        for run in cell.paragraphs[0].runs: run.bold = True; run.font.size = Pt(7.5)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for sname in ["A \u2014 Std. RAG", "B \u2014 No Policy", "C \u2014 No AR", "D \u2014 Full"]:
        r = tbl4.add_row().cells
        for cell, txt in zip(r, [sname, "[TBD]", "[TBD]", "[TBD]", "[TBD]", "[TBD]"]):
            cell.text = txt
            for run in cell.paragraphs[0].runs: run.font.size = Pt(7.5)

    add_para(doc, (
        "Primary comparison A vs. D: p = [TBD \u2014 REAL BENCHMARK], "
        "effect size = [TBD], 95% CI = [TBD]. Holm-Bonferroni corrected."
    ), size=9, italic=True)

    add_heading(doc, "C.  Adaptive Policy Behavior (RQ2, RQ3)", size=9, space_before=3)
    add_para(doc, (
        "Human annotators achieved \u03ba = [TBD] on expected policy action labels. System D selected "
        "the annotator-expected action [TBD]% of the time on the held-out test set. On conflict "
        "cases, System A produced unsupported assertions at [TBD]% vs. [TBD]% for System D (RQ3). "
        "On ABSTAIN_OR_UNCERTAIN cases, System D correctly abstained [TBD]% of the time."
    ), size=9, italic=True)

    add_heading(doc, "D.  Efficiency and Cost (RQ4)", size=9, space_before=3)
    add_heading(doc, "TABLE V \u2014 Latency and Cost (Test Set; TBD)", size=8.5, space_before=2)
    tbl5 = doc.add_table(rows=1, cols=6)
    tbl5.style = 'Table Grid'
    hdr5 = tbl5.rows[0].cells
    for cell, txt in zip(hdr5, ["Sys.", "Mean(ms)", "Med.", "p95", "Tok.", "Cost($)"]):
        cell.text = txt
        for run in cell.paragraphs[0].runs: run.bold = True; run.font.size = Pt(7.5)
    for sname in ["A", "B", "C", "D"]:
        r = tbl5.add_row().cells
        for cell, txt in zip(r, [sname, "[TBD]", "[TBD]", "[TBD]", "[TBD]", "[TBD]"]):
            cell.text = txt
            for run in cell.paragraphs[0].runs: run.font.size = Pt(7.5)

    add_heading(doc, "E.  Controlled Synthetic Validation", size=9, space_before=3)
    add_para(doc, (
        "[OPTIONAL SYNTHETIC VALIDATION \u2014 TO BE INSERTED]. If a controlled synthetic smoke-test "
        "is available, it will be reported here with the explicit label: \u2018Synthetic Engineering "
        "Smoke Test.\u2019 Such results are engineering validation of pipeline behavior and are NOT "
        "evidence of real-world system performance. They will not be mixed with real-world benchmark "
        "results and will not be used to claim accuracy improvements."
    ), size=9, italic=True)

    # ── VI. LIMITATIONS AND CONCLUSION ───────────────────────────────────────
    add_heading(doc, "VI.  LIMITATIONS AND CONCLUSION", size=9, space_before=5)

    add_para(doc, (
        "Benchmark Status. The benchmark is pending human validation and adjudication. The AI "
        "preliminary annotation (AI_PRELIMINARY_REVIEW) is not used as ground truth. "
        "FEVEROUS Evidence. All 500 FEVEROUS candidates were excluded at screening due to irrecoverable "
        "evidence text, limiting diversity of naturally occurring conflict types. "
        "AI-Assisted Annotation. Two independent human annotators will validate a 50-case stratified "
        "subset; AI labels and human-validated labels are explicitly distinguished. "
        "LLM Judge Bias. Mitigated via system anonymization and 20%-subset human validation, but "
        "residual bias cannot be fully eliminated. "
        "Authority Detection. The AuthorityDetector returns UNKNOWN when source-authority metadata is "
        "absent, limiting authority conflict coverage. "
        "NLI Scope. SemanticDetector operates on sentence pairs and may miss cross-paragraph conflicts."
    ), size=9)

    add_heading(doc, "Conclusion", size=9, space_before=3)
    add_para(doc, (
        "We presented ConflictLens, a conflict-aware RAG framework addressing the gap between retrieval "
        "and generation when evidence is mutually inconsistent. ConflictLens combines a provenance-aware "
        "retrieval foundation, a multi-modal Conflict Intelligence Engine (Numerical, Temporal, Version, "
        "Authority, Semantic detectors), canonical blocking to bound NLI cost, deterministic conflict "
        "clustering, and calibrated severity/trust estimation. A deterministic Adaptive Response Policy "
        "maps estimates to four response strategies without relying on the generator\u2019s "
        "self-reported confidence. The four-system ablation design isolates each component\u2019s "
        "contribution. Evaluation against the sealed benchmark will determine whether ConflictLens "
        "jointly improves factual correctness, faithfulness, and appropriate uncertainty expression "
        "relative to Standard RAG."
    ), size=9)

    # ── REFERENCES ────────────────────────────────────────────────────────────
    add_heading(doc, "REFERENCES", size=9, space_before=6)

    refs = [
        ("[1]", "P. Lewis et al., \u201cRetrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\u201d NeurIPS, 2020."),
        ("[2]", "K. Guu et al., \u201cREALM: Retrieval-Augmented Language Model Pre-Training,\u201d ICML, 2020."),
        ("[3]", "K. Shuster et al., \u201cRetrieval Augmentation Reduces Hallucination in Conversation,\u201d EMNLP Findings, 2021."),
        ("[4]", "Z. Guo et al., \u201cTowards Faithful Explanations for Text Classification,\u201d ACL, 2022."),
        ("[5]", "S. Kadavath et al., \u201cLanguage Models (Mostly) Know What They Know,\u201d arXiv, 2022."),
        ("[6]", "H. Trivedi et al., \u201cMuSiQue: Multihop Questions via Single-hop Composition,\u201d TACL, 2022."),
        ("[7]", "A. Fan et al., \u201cELI5: Long Form Question Answering,\u201d ACL, 2019."),
        ("[8]", "J. Maynez et al., \u201cOn Faithfulness and Factuality in Abstractive Summarization,\u201d ACL, 2020."),
        ("[9]", "E. Durmus et al., \u201cFEQA: A QA Evaluation Framework for Faithfulness,\u201d ACL, 2020."),
        ("[10]", "S. Longpre et al., \u201cEntity-Based Knowledge Conflicts in Question Answering,\u201d EMNLP, 2021."),
        ("[11]", "J. Xie et al., \u201cAdaptive Chameleon or Stubborn Sloth,\u201d ICLR, 2024."),
        ("[12]", "J. Stacey et al., \u201cNatural Language Inference for Fact Checking,\u201d ACL, 2021."),
        ("[13]", "P. Laban et al., \u201cSummaC: Re-Visiting NLI-based Models for Inconsistency Detection,\u201d TACL, 2022."),
        ("[14]", "P. He et al., \u201cDeBERTa: Decoding-enhanced BERT with Disentangled Attention,\u201d ICLR, 2021."),
        ("[15]", "M. Schlichtkrull et al., \u201cAVeriTeC: A Dataset for Real-World Claim Verification,\u201d NeurIPS, 2023."),
        ("[16]", "R. Aly et al., \u201cFEVEROUS: Fact Extraction and VERification Over Unstructured and Structured information,\u201d NeurIPS, 2021."),
        ("[17]", "B. Bohnet et al., \u201cAttributed Question Answering,\u201d arXiv, 2022."),
    ]
    for tag, text in refs:
        add_reference(doc, tag, text)

    # ── SAVE ─────────────────────────────────────────────────────────────────
    doc.save(OUT)
    print(f"DOCX saved to: {OUT}")
    return OUT


if __name__ == "__main__":
    out = build_paper()
    print("Done. Open the file in Microsoft Word to verify two-column layout.")
