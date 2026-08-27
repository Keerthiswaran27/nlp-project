"""Inspect AVeriTeC 'Conflicting Evidence/Cherrypicking' and 'Not Enough Evidence' cases."""
import json

with open('data/benchmark/benchmark_v1/candidates/human_review_queue.jsonl') as f:
    cands = {json.loads(l)['candidate_id']: json.loads(l) for l in f if l.strip()}

# Conflicting Evidence cases are most promising for REAL ConflictLens labels
conflicting = [c for c in cands.values()
               if c.get('source_dataset_label') == 'Conflicting Evidence/Cherrypicking']
print(f"Conflicting Evidence/Cherrypicking cases: {len(conflicting)}")
for c in conflicting:
    ev = c.get('evidence', [])
    cid = c['candidate_id']
    query = c.get('query_or_claim', '')[:120]
    print(f"--- {cid} ---")
    print(f"Query: {query}")
    for i, e in enumerate(ev[:4]):
        wc = len(e.split())
        print(f"  Ev[{i}] ({wc}w): {e[:250]}")
    print()

print("=" * 60)
nee = [c for c in cands.values()
       if c.get('source_dataset_label') == 'Not Enough Evidence']
print(f"Not Enough Evidence cases: {len(nee)}")
for c in nee[:4]:
    ev = c.get('evidence', [])
    cid = c['candidate_id']
    query = c.get('query_or_claim', '')[:120]
    print(f"--- {cid} ---")
    print(f"Query: {query}")
    for i, e in enumerate(ev[:2]):
        wc = len(e.split())
        print(f"  Ev[{i}] ({wc}w): {e[:250]}")
    print()
