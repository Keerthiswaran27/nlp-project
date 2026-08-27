"""
Phase 4A: Deep provenance spot-check of the 29 Tier-1 candidates.
For each, prints full evidence text, URLs, and a REAL/CONTROLLED assessment
based on evidence-text content alone.
"""
import sys, io
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import json

with open('data/benchmark/benchmark_v1/candidates/real_screened_candidates.jsonl', encoding='utf-8') as f:
    screened = [json.loads(l) for l in f if l.strip()]

tier1 = [r for r in screened if r['auto_tier'] == 1]
tier1_sorted = sorted(tier1, key=lambda x: x['auto_status'])

print(f"Tier-1 candidates for deep provenance check: {len(tier1)}")
print()

with open('docs/tier1_provenance_check.txt', 'w', encoding='utf-8') as out:
    for r in tier1:
        cid    = r['candidate_id']
        query  = r['query']
        ev_a   = r['evidence_a']
        ev_b   = r['best_ev_b']
        status = r['auto_status']
        sigs   = r['conflict_signals']
        urls   = r['source_urls'][:4]  # first 4 URLs max

        out.write(f"{'='*70}\n")
        out.write(f"ID:     {cid}\n")
        out.write(f"STATUS: {status}\n")
        out.write(f"TIER:   {r['auto_tier']}\n")
        out.write(f"Query:  {query[:130]}\n")
        out.write(f"Src lbl: {sigs.get('source_dataset_label','')}\n")
        out.write(f"Num sig: {sigs.get('numerical_detail','—')}\n")
        out.write(f"Tmp sig: {sigs.get('temporal_detail','—')}\n")
        out.write(f"Ev overlap: {sigs.get('ev_token_overlap','?')}\n")
        out.write(f"Ev_A ({sigs.get('ev_a_words',0)}w): {ev_a[:300]}\n")
        out.write(f"Ev_B ({sigs.get('best_ev_b_words',0)}w): {ev_b[:300]}\n")
        out.write(f"URLs: {urls}\n\n")
