"""
Phase 4A evidence-quality audit.
Uses ONLY evidence-grounded signals (word counts, regex patterns, schema fields).
Does NOT use AI conflict_type as ground truth.
"""
import json, re
from collections import Counter

# ── Load data ────────────────────────────────────────────────────────────────
with open('data/benchmark/benchmark_v1/candidates/human_review_queue.jsonl') as f:
    candidates = {json.loads(l)['candidate_id']: json.loads(l) for l in f if l.strip()}

with open('data/benchmark/benchmark_v1/annotations/ai_full_annotations.jsonl') as f:
    ai_annos = {json.loads(l)['candidate_id']: json.loads(l) for l in f if l.strip()}


def score_candidate(c):
    """
    Score a candidate on evidence-grounded quality signals only.
    Higher = better evidence quality.
    Maximum possible ≈ 15.
    """
    ev = c.get('evidence', [])
    ev_a = ev[0] if len(ev) > 0 else ''
    ev_b = ev[1] if len(ev) > 1 else ''
    score = 0
    notes = []

    words_a = len(ev_a.split())
    words_b = len(ev_b.split())

    # Evidence sufficiency
    if words_a >= 15:
        score += 2; notes.append('ev_a_ok')
    elif words_a >= 5:
        score += 1
    if words_b >= 15:
        score += 2; notes.append('ev_b_ok')
    elif words_b >= 5:
        score += 1

    # Schema fields set during mining/screening
    if c.get('same_underlying_fact') is True:
        score += 1; notes.append('same_fact')
    ec = c.get('evidence_completeness', '')
    if ec == 'COMPLETE':
        score += 2; notes.append('ev_complete')
    elif ec == 'PARTIAL':
        score += 1
    if c.get('provenance_status') == 'AVAILABLE':
        score += 2; notes.append('provenance')
    ss = c.get('screening_status', '')
    if ss == 'REVIEW_WORTHY':
        score += 2; notes.append('review_worthy')
    elif ss == 'AMBIGUOUS':
        score += 1

    # Explicit numerical disagreement signal
    pat = r'\b\d+(?:[.,]\d+)?(?:\s*(?:%|billion|million|thousand|percent|bn|mn))?\b'
    nums_a = set(re.findall(pat, ev_a, re.I))
    nums_b = set(re.findall(pat, ev_b, re.I))
    if nums_a and nums_b and nums_a != nums_b:
        score += 3; notes.append('num_conflict_signal')

    # Temporal signal
    years_a = set(re.findall(r'\b(19|20)\d{2}\b', ev_a))
    years_b = set(re.findall(r'\b(19|20)\d{2}\b', ev_b))
    if years_a and years_b and years_a != years_b:
        score += 2; notes.append('temporal_signal')

    # Rich provenance
    urls = c.get('source_urls_or_document_ids', [])
    if isinstance(urls, list) and len(urls) >= 2:
        score += 1; notes.append('multi_url')

    return score, notes, words_a, words_b


# ── Score all candidates ─────────────────────────────────────────────────────
scored = []
for cid, c in candidates.items():
    score, notes, wa, wb = score_candidate(c)
    ai = ai_annos.get(cid, {})
    scored.append({
        'candidate_id': cid,
        'evidence_score': score,
        'score_notes': notes,
        'screening_status': c.get('screening_status'),
        'evidence_completeness': c.get('evidence_completeness'),
        'provenance_status': c.get('provenance_status'),
        'same_underlying_fact': c.get('same_underlying_fact'),
        'ev_a_words': wa,
        'ev_b_words': wb,
        'ai_conflict_exists': ai.get('conflict_exists', 'UNKNOWN'),
        'ai_conflict_type': ai.get('conflict_type', 'UNKNOWN'),
        'ai_confidence': ai.get('annotation_confidence', 'UNKNOWN'),
        'query': c.get('query_or_claim', '')[:100],
        'source_dataset': c.get('source_dataset', ''),
    })

scored.sort(key=lambda x: x['evidence_score'], reverse=True)

# ── Tiers ────────────────────────────────────────────────────────────────────
tier1  = [s for s in scored if s['evidence_score'] >= 10]
tier2  = [s for s in scored if 7 <= s['evidence_score'] < 10]
tier3  = [s for s in scored if 5 <= s['evidence_score'] < 7]
weak   = [s for s in scored if s['evidence_score'] < 5]

print("=" * 70)
print("PHASE 4A EVIDENCE-QUALITY AUDIT")
print("=" * 70)
print(f"\nTotal candidates:              {len(scored)}")
print(f"Tier 1  (score >= 10, strong): {len(tier1)}")
print(f"Tier 2  (score 7-9):           {len(tier2)}")
print(f"Tier 3  (score 5-6):           {len(tier3)}")
print(f"Weak    (score < 5):           {len(weak)}")

print("\n--- Score distribution ---")
dist = Counter(s['evidence_score'] for s in scored)
for k in sorted(dist):
    print(f"  score={k:>3}: {dist[k]:>4} candidates")

print("\n--- Provenance availability ---")
print(Counter(s['provenance_status'] for s in scored))
print("--- Evidence completeness ---")
print(Counter(s['evidence_completeness'] for s in scored))
print("--- Screening status ---")
print(Counter(s['screening_status'] for s in scored))

print("\n--- Evidence B word-count distribution ---")
b_words = [s['ev_b_words'] for s in scored]
print(f"  ev_b < 5 words (insufficient):  {sum(1 for w in b_words if w < 5)}")
print(f"  ev_b 5-14 words (marginal):     {sum(1 for w in b_words if 5 <= w < 15)}")
print(f"  ev_b >= 15 words (sufficient):  {sum(1 for w in b_words if w >= 15)}")

print("\n--- Numerical conflict signal ---")
n_num = sum(1 for s in scored if 'num_conflict_signal' in s['score_notes'])
n_temp = sum(1 for s in scored if 'temporal_signal' in s['score_notes'])
print(f"  Candidates with numerical disagreement signal: {n_num}")
print(f"  Candidates with temporal disagreement signal:  {n_temp}")

print("\n--- Top 20 Tier-1 candidates (evidence-grounded quality only) ---")
for s in tier1[:20]:
    print(f"  {s['candidate_id']:15} score={s['evidence_score']:>2}  "
          f"ev_b={s['ev_b_words']:>3}w  [{','.join(s['score_notes'])}]")
    print(f"    {s['query']}")

# Save scored output for further use
with open('data/benchmark/benchmark_v1/candidates/evidence_quality_scores.jsonl', 'w') as f:
    for s in scored:
        f.write(json.dumps(s) + '\n')
print(f"\nScored candidates saved to data/benchmark/benchmark_v1/candidates/evidence_quality_scores.jsonl")
