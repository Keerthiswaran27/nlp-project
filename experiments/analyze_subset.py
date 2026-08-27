import json

ai_file = "data/benchmark/benchmark_v1/annotations/ai_full_annotations.jsonl"
val_file = "data/benchmark/benchmark_v1/annotations/human_validation_queue.jsonl"

with open(ai_file) as f:
    ai_annos = {json.loads(line)["candidate_id"]: json.loads(line) for line in f if line.strip()}

with open(val_file) as f:
    val_cands = [json.loads(line) for line in f if line.strip()]

stats = {
    "total": len(val_cands),
    "exists": {}, "types": {}, "sev": {}, "action": {}, "conf": {}
}

strong_cases = []

for c in val_cands:
    cid = c["candidate_id"]
    a = ai_annos[cid]
    
    for k, d in [("conflict_exists", "exists"), ("conflict_type", "types"), 
                 ("severity", "sev"), ("expected_policy_action", "action"),
                 ("annotation_confidence", "conf")]:
        v = a.get(k, "UNKNOWN")
        stats[d][v] = stats[d].get(v, 0) + 1
        
    if a.get("conflict_exists") == "YES" and a.get("severity") == "HIGH":
        strong_cases.append((cid, a["conflict_type"], a["reasoning"]))
    elif a.get("annotation_confidence") == "LOW":
        strong_cases.append((cid, a["conflict_type"], a["reasoning"]))

print(json.dumps(stats, indent=2))
print("STRONG CASES:", json.dumps(strong_cases[:10], indent=2))
