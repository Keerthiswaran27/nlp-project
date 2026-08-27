"""
Select a 30-case human validation pilot from the 118-case queue.
Prioritizes Tier 1 cases, strips AI/source labels, and saves to a new queue.
"""
import json
import random

with open('data/benchmark/benchmark_v1/annotations/real_human_review_queue.jsonl', encoding='utf-8') as f:
    queue = [json.loads(l) for l in f if l.strip()]

# Filter into tiers
tier1 = [c for c in queue if c['auto_tier'] == 1]
tier2 = [c for c in queue if c['auto_tier'] == 2]

# Sort Tier 1 by best evidence words to ensure highest quality
tier1 = sorted(tier1, key=lambda x: (x['conflict_signals_summary'].get('ev_a_words', 0) + x['conflict_signals_summary'].get('best_ev_b_words', 0)), reverse=True)
tier2 = sorted(tier2, key=lambda x: (x['conflict_signals_summary'].get('ev_a_words', 0) + x['conflict_signals_summary'].get('best_ev_b_words', 0)), reverse=True)

# Select 30 cases
# We have exactly 29 Tier 1 cases. We'll take all 29, plus 1 strong Tier 2 case.
selected = tier1[:29]
if len(selected) < 30 and tier2:
    selected.append(tier2[0])

# Shuffle for presentation order (optional, but good to avoid clumped types)
random.seed(42)
random.shuffle(selected)

pilot_queue = []
for c in selected:
    # Explicitly blind the entry
    blinded = {
        'candidate_id': c['candidate_id'],
        'query': c['query'],
        'evidence_A': c['evidence_a'],
        'evidence_B': c['evidence_b'],
        'source_urls': c['source_urls'],
        'automated_screening_notes': c['automated_screening_notes']
        # Deliberately omitting all AI labels, confidences, dataset labels
    }
    pilot_queue.append(blinded)

out_path = 'data/benchmark/benchmark_v1/annotations/real_human_pilot_30.jsonl'
with open(out_path, 'w', encoding='utf-8') as f:
    for p in pilot_queue:
        f.write(json.dumps(p, ensure_ascii=False) + '\n')

print(f"Created 30-case pilot queue at {out_path}")
