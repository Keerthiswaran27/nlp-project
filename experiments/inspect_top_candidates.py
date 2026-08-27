"""Inspect top-5 highest-scoring candidates to assess REAL/CONTROLLED feasibility."""
import json

with open('data/benchmark/benchmark_v1/candidates/human_review_queue.jsonl') as f:
    candidates = {json.loads(l)['candidate_id']: json.loads(l) for l in f if l.strip()}

top_ids = ['AV_local_74','AV_local_95','AV_local_373','AV_local_371','AV_local_379',
           'AV_local_60','AV_local_71','AV_local_82','AV_local_103']

for cid in top_ids:
    c = candidates.get(cid, {})
    ev = c.get('evidence', [])
    ev_a = ev[0] if ev else ''
    ev_b = ev[1] if len(ev) > 1 else ''
    wa = len(ev_a.split())
    wb = len(ev_b.split())
    label = c.get('source_dataset_label','')
    ctype = c.get('candidate_conflict_type','')
    print(f"=== {cid} (src_label={label}, ctype_hint={ctype}) ===")
    q = c.get('query_or_claim','')
    print(f"Query: {q[:150]}")
    print(f"Ev A ({wa}w): {ev_a[:250]}")
    print(f"Ev B ({wb}w): {ev_b[:250]}")
    print()
