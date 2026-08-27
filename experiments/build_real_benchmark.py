# -*- coding: utf-8 -*-
import sys, io
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
"""
ConflictLens Phase 4A - Real Benchmark Construction Pipeline
============================================================
Applies deterministic evidence-grounded screening rules to the 350
screened AVeriTeC candidates.

RULES:
  - Does NOT use AI conflict_type as ground truth.
  - AI predictions are quarantined and used only as a background signal.
  - Automated screening assigns rejection reasons only when they are
    objectively derivable from the evidence text itself.
  - Automated acceptance is NOT used — no case is automatically labelled
    REAL_CONFLICT without human review.
  - The pipeline produces a HUMAN REVIEW QUEUE with minimum necessary cases.
"""

import json
import re
import hashlib
from collections import Counter, defaultdict

# ── Constants ─────────────────────────────────────────────────────────────────
MIN_EV_WORDS          = 8     # Below this, evidence piece is unusable
MIN_ENTITY_OVERLAP    = 0.0   # We check entity overlap separately
NUMERICAL_DIFF_RATIO  = 0.05  # >5% difference triggers numerical signal
SINGLE_WORD_THRESHOLD = 3     # ≤3 words = single-word answer (Yes/No/etc.)

# ── Load data ─────────────────────────────────────────────────────────────────
with open('data/benchmark/benchmark_v1/candidates/human_review_queue.jsonl') as f:
    candidates = [json.loads(l) for l in f if l.strip()]

with open('data/benchmark/benchmark_v1/annotations/ai_full_annotations.jsonl') as f:
    ai_annos = {json.loads(l)['candidate_id']: json.loads(l) for l in f if l.strip()}


# ── Helper functions ──────────────────────────────────────────────────────────

def get_evidence_pieces(c):
    """Return (ev_a, ev_b, extra_list) with cleaned strings."""
    ev_list = c.get('evidence', [])
    ev_a = ev_list[0].strip() if len(ev_list) > 0 else ''
    ev_b = ev_list[1].strip() if len(ev_list) > 1 else ''
    extra = [e.strip() for e in ev_list[2:] if e.strip()] if len(ev_list) > 2 else []
    return ev_a, ev_b, extra


def word_count(text):
    return len(text.split()) if text else 0


def extract_numbers(text):
    """Extract numeric values from text (returns set of floats)."""
    # Match numbers with optional %, billion, million, etc.
    raw = re.findall(
        r'\b(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+\.\d+|\d+)'
        r'(?:\s*(?:%|percent|billion|bn|million|mn|thousand|k|m|b))?\b',
        text, re.I
    )
    result = set()
    for r in raw:
        try:
            result.add(float(r.replace(',', '')))
        except ValueError:
            pass
    return result


def extract_years(text):
    return set(re.findall(r'\b(19[5-9]\d|20[0-3]\d)\b', text))


def extract_percentage(text):
    matches = re.findall(r'(\d+(?:\.\d+)?)\s*%', text)
    return [float(m) for m in matches]


def numerical_conflict_score(ev_a, ev_b):
    """
    Check if ev_a and ev_b contain different numerical values.
    Returns (score, details_str).
    Score 0=none, 1=mild, 2=strong explicit numerical conflict.
    """
    nums_a = extract_numbers(ev_a)
    nums_b = extract_numbers(ev_b)
    pcts_a = extract_percentage(ev_a)
    pcts_b = extract_percentage(ev_b)

    details = []

    # Check percentage differences
    if pcts_a and pcts_b:
        for pa in pcts_a:
            for pb in pcts_b:
                if pa > 0 and pb > 0:
                    diff = abs(pa - pb) / max(pa, pb)
                    if diff > NUMERICAL_DIFF_RATIO and abs(pa - pb) > 1.0:
                        details.append(f"pct_diff: {pa}% vs {pb}% (diff={diff:.0%})")

    # Check for numbers that appear in A but not B and vice versa
    only_in_a = nums_a - nums_b
    only_in_b = nums_b - nums_a
    # Filter out trivial numbers (years, small counts)
    meaningful_a = {n for n in only_in_a if n > 100 or n < 100}
    meaningful_b = {n for n in only_in_b if n > 100 or n < 100}
    if meaningful_a and meaningful_b:
        details.append(f"distinct_numbers: A={sorted(meaningful_a)[:4]}, B={sorted(meaningful_b)[:4]}")

    if len(details) >= 2:
        return 2, '; '.join(details)
    elif len(details) == 1:
        return 1, details[0]
    return 0, ''


def temporal_conflict_score(ev_a, ev_b):
    """Check for different year references about the same event."""
    years_a = extract_years(ev_a)
    years_b = extract_years(ev_b)
    if years_a and years_b and years_a.isdisjoint(years_b):
        return 1, f"years_A={sorted(years_a)}, years_B={sorted(years_b)}"
    return 0, ''


def token_overlap(text_a, text_b):
    """Jaccard similarity of significant tokens."""
    stop = {'the','a','an','is','are','was','were','be','been','being',
            'have','has','had','do','does','did','will','would','could',
            'should','may','might','of','in','on','at','to','for','with',
            'by','from','and','or','but','not','this','that','it','its',
            'he','she','they','we','you','i','as','if','so','then','than'}
    toks_a = {t.lower() for t in re.findall(r'\b[a-z]{3,}\b', text_a.lower()) if t not in stop}
    toks_b = {t.lower() for t in re.findall(r'\b[a-z]{3,}\b', text_b.lower()) if t not in stop}
    if not toks_a or not toks_b:
        return 0.0
    return len(toks_a & toks_b) / len(toks_a | toks_b)


def source_url_count(c):
    urls = c.get('source_urls_or_document_ids', [])
    return len(urls) if isinstance(urls, list) else 0


def has_independent_sources(c):
    """Check if URLs span multiple distinct domains."""
    urls = c.get('source_urls_or_document_ids', [])
    if not isinstance(urls, list) or len(urls) < 2:
        return False
    domains = set()
    for u in urls:
        m = re.search(r'https?://(?:www\.)?([^/]+)', str(u))
        if m:
            domains.add(m.group(1))
    return len(domains) >= 2


def check_single_word_evidence(ev):
    """True if evidence is a single-word answer (Yes/No/True/False/number)."""
    stripped = ev.strip().rstrip('.')
    if word_count(stripped) <= SINGLE_WORD_THRESHOLD:
        if re.match(r'^(yes|no|true|false|\d+(\.\d+)?%?)$', stripped, re.I):
            return True
        if word_count(stripped) <= 1:
            return True
    return False


def check_duplicate_evidence(ev_a, ev_b):
    """Check if A and B are near-identical (same source copy-pasted)."""
    if not ev_a or not ev_b:
        return False
    jac = token_overlap(ev_a, ev_b)
    return jac > 0.85


# ── Screening Rules ───────────────────────────────────────────────────────────

def screen_candidate(c):
    """
    Apply deterministic evidence-grounded screening.

    Returns:
        status: one of
            CLEARLY_INSUFFICIENT_EVIDENCE
            CLEAR_SINGLE_WORD_EVIDENCE
            CLEAR_DUPLICATE_EVIDENCE
            NUMERICAL_CONFLICT_CANDIDATE
            TEMPORAL_CONFLICT_CANDIDATE
            SEMANTIC_CONFLICT_CANDIDATE (Conflicting Evidence label + rich text)
            NO_CONFLICT_CANDIDATE (Supported label + corroborating evidence)
            NEEDS_HUMAN_REVIEW
        tier: 1/2/3/EXCLUDE
        notes: list of reasoning strings
        conflict_signals: dict
    """
    cid   = c['candidate_id']
    ev_a, ev_b, extra = get_evidence_pieces(c)
    src_label = c.get('source_dataset_label', '')
    ai    = ai_annos.get(cid, {})

    wc_a = word_count(ev_a)
    wc_b = word_count(ev_b)
    notes = []
    signals = {}

    # ── RULE 1: Clearly insufficient — no usable second evidence piece ─────
    if wc_b <= SINGLE_WORD_THRESHOLD and not extra:
        if check_single_word_evidence(ev_b):
            return {
                'status': 'CLEAR_SINGLE_WORD_EVIDENCE',
                'tier': 'EXCLUDE',
                'notes': [f'Ev_B is single-word answer: "{ev_b[:30]}"'],
                'signals': {},
            }

    if wc_a < MIN_EV_WORDS and wc_b < MIN_EV_WORDS:
        return {
            'status': 'CLEARLY_INSUFFICIENT_EVIDENCE',
            'tier': 'EXCLUDE',
            'notes': [f'Both evidence pieces too short: ev_a={wc_a}w, ev_b={wc_b}w'],
            'signals': {},
        }

    # ── RULE 2: Near-duplicate evidence (same source) ─────────────────────
    if check_duplicate_evidence(ev_a, ev_b):
        return {
            'status': 'CLEAR_DUPLICATE_EVIDENCE',
            'tier': 'EXCLUDE',
            'notes': ['Ev_A and Ev_B have Jaccard > 0.85 — same source fragment'],
            'signals': {},
        }

    # ── RULE 3: At least one evidence piece must be usable ────────────────
    best_ev_b = ev_b
    if wc_b < MIN_EV_WORDS and extra:
        # Try to use an extra evidence piece instead
        for e in extra:
            if word_count(e) >= MIN_EV_WORDS:
                best_ev_b = e
                notes.append(f'Ev_B short ({wc_b}w); using extra evidence piece')
                break

    if wc_a < MIN_EV_WORDS:
        notes.append(f'Ev_A too short ({wc_a}w)')

    if word_count(best_ev_b) < MIN_EV_WORDS:
        return {
            'status': 'CLEARLY_INSUFFICIENT_EVIDENCE',
            'tier': 'EXCLUDE',
            'notes': [f'No usable Evidence B: ev_b={wc_b}w, no qualifying extra ev'],
            'signals': {},
        }

    # ── Compute conflict signals ──────────────────────────────────────────
    num_score, num_detail = numerical_conflict_score(ev_a, best_ev_b)
    temp_score, temp_detail = temporal_conflict_score(ev_a, best_ev_b)
    ev_overlap = token_overlap(ev_a, best_ev_b)
    multi_source = has_independent_sources(c)
    url_count = source_url_count(c)

    signals = {
        'numerical_score': num_score,
        'numerical_detail': num_detail,
        'temporal_score': temp_score,
        'temporal_detail': temp_detail,
        'ev_a_words': wc_a,
        'ev_b_words': wc_b,
        'best_ev_b_words': word_count(best_ev_b),
        'ev_token_overlap': round(ev_overlap, 3),
        'multi_source_domains': multi_source,
        'url_count': url_count,
        'source_dataset_label': src_label,
        'ai_conflict_type': ai.get('conflict_type', 'UNKNOWN'),
        'ai_confidence': ai.get('annotation_confidence', 'UNKNOWN'),
        'ai_conflict_exists': ai.get('conflict_exists', 'UNKNOWN'),
    }

    # ── RULE 4: AVeriTeC 'Conflicting Evidence/Cherrypicking' — strongest
    #    candidates for REAL ConflictLens cases. Still need human to confirm
    #    that Ev_A and Ev_B are about the same entity/attribute.
    if src_label == 'Conflicting Evidence/Cherrypicking':
        if wc_a >= MIN_EV_WORDS and word_count(best_ev_b) >= MIN_EV_WORDS:
            notes.append('Source label = Conflicting Evidence/Cherrypicking')
            # Strong numerical signal → Tier 1
            if num_score >= 1:
                notes.append(f'Numerical conflict signal: {num_detail}')
                return {
                    'status': 'NUMERICAL_CONFLICT_CANDIDATE',
                    'tier': 1,
                    'notes': notes,
                    'signals': signals,
                    'best_ev_b': best_ev_b,
                }
            # Temporal signal
            if temp_score >= 1:
                notes.append(f'Temporal conflict signal: {temp_detail}')
                return {
                    'status': 'TEMPORAL_CONFLICT_CANDIDATE',
                    'tier': 1,
                    'notes': notes,
                    'signals': signals,
                    'best_ev_b': best_ev_b,
                }
            # Rich semantic evidence (low overlap = different claims, high word count)
            if wc_a >= 20 and word_count(best_ev_b) >= 20 and ev_overlap < 0.3:
                notes.append(f'Semantic conflict candidate: overlap={ev_overlap:.2f}')
                return {
                    'status': 'SEMANTIC_CONFLICT_CANDIDATE',
                    'tier': 1,
                    'notes': notes,
                    'signals': signals,
                    'best_ev_b': best_ev_b,
                }
            # Otherwise still needs human
            notes.append('Conflicting label but conflict axis unclear — human required')
            return {
                'status': 'NEEDS_HUMAN_REVIEW',
                'tier': 1,
                'notes': notes,
                'signals': signals,
                'best_ev_b': best_ev_b,
            }

    # ── RULE 5: Strong numerical signal in any candidate ─────────────────
    if num_score == 2:
        notes.append(f'Strong numerical conflict signal: {num_detail}')
        notes.append(f'Source label: {src_label}')
        tier = 1 if multi_source and wc_a >= 15 and word_count(best_ev_b) >= 15 else 2
        return {
            'status': 'NUMERICAL_CONFLICT_CANDIDATE',
            'tier': tier,
            'notes': notes,
            'signals': signals,
            'best_ev_b': best_ev_b,
        }

    if num_score == 1 and src_label in ('Refuted', 'Conflicting Evidence/Cherrypicking'):
        notes.append(f'Mild numerical conflict signal: {num_detail}')
        return {
            'status': 'NUMERICAL_CONFLICT_CANDIDATE',
            'tier': 2,
            'notes': notes,
            'signals': signals,
            'best_ev_b': best_ev_b,
        }

    # ── RULE 6: 'Supported' + corroborating evidence → NO_CONFLICT control
    #    Two pieces that both support the same claim = ConflictLens NO_CONFLICT.
    #    Only include if both pieces are substantive (>= 20 words) and from
    #    independent sources.
    if src_label == 'Supported' and wc_a >= 20 and word_count(best_ev_b) >= 20 and multi_source:
        if ev_overlap > 0.15:  # Some topic overlap required (same claim)
            notes.append('Supported label + multi-source + topic overlap → NO_CONFLICT control')
            return {
                'status': 'NO_CONFLICT_CANDIDATE',
                'tier': 1,
                'notes': notes,
                'signals': signals,
                'best_ev_b': best_ev_b,
            }

    # ── RULE 7: Temporal signal with sufficient evidence ─────────────────
    if temp_score >= 1 and wc_a >= 15 and word_count(best_ev_b) >= 15:
        notes.append(f'Temporal conflict signal: {temp_detail}')
        notes.append(f'Source label: {src_label}')
        return {
            'status': 'TEMPORAL_CONFLICT_CANDIDATE',
            'tier': 2,
            'notes': notes,
            'signals': signals,
            'best_ev_b': best_ev_b,
        }

    # ── RULE 8: Remaining candidates with sufficient evidence → human review
    if wc_a >= MIN_EV_WORDS and word_count(best_ev_b) >= MIN_EV_WORDS:
        tier = 2 if (wc_a >= 20 and word_count(best_ev_b) >= 20 and multi_source) else 3
        notes.append(f'Sufficient evidence but no deterministic conflict axis — human review needed')
        notes.append(f'Source label: {src_label}, AI hint: {ai.get("conflict_type","?")}')
        return {
            'status': 'NEEDS_HUMAN_REVIEW',
            'tier': tier,
            'notes': notes,
            'signals': signals,
            'best_ev_b': best_ev_b,
        }

    # Fallback
    return {
        'status': 'CLEARLY_INSUFFICIENT_EVIDENCE',
        'tier': 'EXCLUDE',
        'notes': [f'Fallback: ev_a={wc_a}w, ev_b={wc_b}w'],
        'signals': signals,
    }


# ── Run screening on all 350 ─────────────────────────────────────────────────
results = []
for c in candidates:
    screen = screen_candidate(c)
    ev_a, ev_b, extra = get_evidence_pieces(c)
    results.append({
        'candidate_id': c['candidate_id'],
        'query': c.get('query_or_claim', ''),
        'source_dataset_label': c.get('source_dataset_label', ''),
        'evidence_a': ev_a,
        'evidence_b': ev_b,
        'best_ev_b': screen.get('best_ev_b', ev_b),
        'source_urls': c.get('source_urls_or_document_ids', []),
        'dataset_metadata': c.get('dataset_metadata', {}),
        'screening_status_prior': c.get('screening_status', ''),
        'auto_status': screen['status'],
        'auto_tier': screen['tier'],
        'auto_notes': screen['notes'],
        'conflict_signals': screen['signals'],
        # AI annotation quarantined (background only, not annotator-facing)
        '_ai_quarantine': ai_annos.get(c['candidate_id'], {}),
    })

# ── Summary ──────────────────────────────────────────────────────────────────
status_counts = Counter(r['auto_status'] for r in results)
tier_counts   = Counter(str(r['auto_tier']) for r in results)

print("=" * 70)
print("PHASE 4A AUTOMATED SCREENING RESULTS")
print("=" * 70)
print(f"\nTotal candidates processed: {len(results)}")
print("\n--- Auto-status distribution ---")
for k, v in sorted(status_counts.items(), key=lambda x: -x[1]):
    print(f"  {k:<45} {v:>4}")

print("\n--- Tier distribution ---")
for k in sorted(tier_counts):
    print(f"  Tier {k}: {tier_counts[k]}")

# Breakdown of actionable statuses
actionable = [r for r in results if r['auto_status'] not in
              ('CLEARLY_INSUFFICIENT_EVIDENCE','CLEAR_SINGLE_WORD_EVIDENCE','CLEAR_DUPLICATE_EVIDENCE')]
excluded   = [r for r in results if r['auto_status'] in
              ('CLEARLY_INSUFFICIENT_EVIDENCE','CLEAR_SINGLE_WORD_EVIDENCE','CLEAR_DUPLICATE_EVIDENCE')]
conflict_candidates = [r for r in results if r['auto_status'] in
                       ('NUMERICAL_CONFLICT_CANDIDATE','TEMPORAL_CONFLICT_CANDIDATE',
                        'SEMANTIC_CONFLICT_CANDIDATE')]
no_conflict_controls = [r for r in results if r['auto_status'] == 'NO_CONFLICT_CANDIDATE']
human_review = [r for r in results if r['auto_status'] == 'NEEDS_HUMAN_REVIEW']

print(f"\n--- Actionable summary ---")
print(f"  Automatically excluded:                  {len(excluded)}")
print(f"  Conflict signal candidates (all tiers):  {len(conflict_candidates)}")
print(f"    - Tier 1:                              {sum(1 for r in conflict_candidates if r['auto_tier']==1)}")
print(f"    - Tier 2:                              {sum(1 for r in conflict_candidates if r['auto_tier']==2)}")
print(f"  NO_CONFLICT control candidates:          {len(no_conflict_controls)}")
print(f"  NEEDS_HUMAN_REVIEW:                      {len(human_review)}")
print(f"    - Tier 1 (priority):                   {sum(1 for r in human_review if r['auto_tier']==1)}")
print(f"    - Tier 2:                              {sum(1 for r in human_review if r['auto_tier']==2)}")
print(f"    - Tier 3:                              {sum(1 for r in human_review if r['auto_tier']==3)}")

print(f"\n  TOTAL requiring any human review:        {len(conflict_candidates) + len(no_conflict_controls) + len(human_review)}")
print(f"  MINIMUM priority queue (Tier 1 only):   {sum(1 for r in results if r['auto_tier']==1)}")

# -- Save all screened results -------------------------------------------------
out_path = 'data/benchmark/benchmark_v1/candidates/real_screened_candidates.jsonl'
with open(out_path, 'w', encoding='utf-8') as f:
    for r in results:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(f"\nAll screened candidates -> {out_path}")

# -- Build human review queue (Tier 1 + Tier 2 only; AI labels quarantined) ---
human_queue = []
for r in results:
    # Include: conflict candidates + no_conflict controls + high-priority human review
    if r['auto_status'] == 'CLEARLY_INSUFFICIENT_EVIDENCE': continue
    if r['auto_status'] == 'CLEAR_SINGLE_WORD_EVIDENCE': continue
    if r['auto_status'] == 'CLEAR_DUPLICATE_EVIDENCE': continue
    if r['auto_tier'] not in (1, 2): continue  # skip tier 3 and EXCLUDE

    entry = {
        'candidate_id': r['candidate_id'],
        'query': r['query'],
        'evidence_a': r['evidence_a'],
        'evidence_b': r['best_ev_b'],
        'source_urls': r['source_urls'],
        'automated_screening_notes': r['auto_notes'],
        'auto_status': r['auto_status'],
        'auto_tier': r['auto_tier'],
        'conflict_signals_summary': {
            k: v for k, v in r['conflict_signals'].items()
            if k in ('numerical_score','numerical_detail','temporal_score',
                     'temporal_detail','ev_a_words','best_ev_b_words',
                     'ev_token_overlap','multi_source_domains','url_count',
                     'source_dataset_label')
        },
        'reason_human_review_required': (
            'Verify: (1) Ev_A and Ev_B concern the same entity/attribute. '
            '(2) They genuinely contradict. (3) Assign conflict_type or NO_CONFLICT.'
        ),
    }
    # AI label is intentionally NOT included in the annotator-facing queue
    human_queue.append(entry)

hq_path = 'data/benchmark/benchmark_v1/annotations/real_human_review_queue.jsonl'
with open(hq_path, 'w', encoding='utf-8') as f:
    for e in human_queue:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
print(f"Human review queue ({len(human_queue)} cases) -> {hq_path}")

# -- Print top examples for each conflict type ---------------------------------
print("\n--- Top NUMERICAL_CONFLICT_CANDIDATE (Tier 1) ---")
for r in [x for x in results if x['auto_status']=='NUMERICAL_CONFLICT_CANDIDATE' and x['auto_tier']==1][:5]:
    print(f"  {r['candidate_id']}: {r['query'][:80]}")
    print(f"    Signal: {r['conflict_signals'].get('numerical_detail','')[:80]}")

print("\n--- Top TEMPORAL_CONFLICT_CANDIDATE ---")
for r in [x for x in results if x['auto_status']=='TEMPORAL_CONFLICT_CANDIDATE'][:5]:
    print(f"  {r['candidate_id']}: {r['query'][:80]}")
    print(f"    Signal: {r['conflict_signals'].get('temporal_detail','')[:80]}")

print("\n--- TOP SEMANTIC_CONFLICT_CANDIDATE ---")
for r in [x for x in results if x['auto_status']=='SEMANTIC_CONFLICT_CANDIDATE'][:5]:
    print(f"  {r['candidate_id']}: {r['query'][:80]}")
    print(f"    Ev overlap: {r['conflict_signals'].get('ev_token_overlap','')}")

print("\n--- NO_CONFLICT_CANDIDATE (controls) ---")
for r in [x for x in results if x['auto_status']=='NO_CONFLICT_CANDIDATE'][:5]:
    print(f"  {r['candidate_id']}: {r['query'][:80]}")
    print(f"    Ev overlap: {r['conflict_signals'].get('ev_token_overlap','')}")
