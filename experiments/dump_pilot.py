import json
with open('data/benchmark/benchmark_v1/annotations/pilot_queue.jsonl', 'r', encoding='utf-8') as f, open('scratch/pilot_dump.txt', 'w', encoding='utf-8') as out:
    for line in f:
        c = json.loads(line)
        out.write(f"ID: {c['candidate_id']}\nClaim: {c['query_or_claim']}\nEvA: {c.get('evidence',[''])[0][:200]}\nEvB: {c.get('evidence',['',''])[1][:200]}\n\n")
