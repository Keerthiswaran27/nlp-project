"""
Analyze the 30-case real human validation pilot.
1. Count CONFLICT, NO_CONFLICT, UNCERTAIN
2. Verify quality
3. Create real_pilot_verified_candidates.jsonl
4. Create docs/real_30_case_pilot_results.md
"""
import json
import os

ANNOTATIONS_FILE = 'data/benchmark/benchmark_v1/annotations/real_pilot_annotator_1.jsonl'
QUEUE_FILE = 'data/benchmark/benchmark_v1/annotations/real_human_pilot_30.jsonl'
VERIFIED_FILE = 'data/benchmark/benchmark_v1/real_pilot_verified_candidates.jsonl'
REPORT_FILE = 'docs/real_30_case_pilot_results.md'

with open(ANNOTATIONS_FILE, 'r', encoding='utf-8') as f:
    annotations = [json.loads(l) for l in f if l.strip()]

with open(QUEUE_FILE, 'r', encoding='utf-8') as f:
    queue_cases = {json.loads(l)['candidate_id']: json.loads(l) for l in f if l.strip()}

total_cases = len(annotations)
conflict_count = sum(1 for a in annotations if a['conflict_exists'] == 'YES')
no_conflict_count = sum(1 for a in annotations if a['conflict_exists'] == 'NO')
uncertain_count = sum(1 for a in annotations if a['conflict_exists'] == 'UNCERTAIN')

type_dist = {}
sev_dist = {}
action_dist = {}
adjudication_needed = 0
verified_candidates = []

for a in annotations:
    cid = a['candidate_id']
    q_case = queue_cases[cid]
    
    if a['conflict_exists'] == 'YES':
        ctype = a.get('conflict_type', 'UNKNOWN')
        type_dist[ctype] = type_dist.get(ctype, 0) + 1
        
        sev = a.get('severity', 0.0)
        sev_dist[sev] = sev_dist.get(sev, 0) + 1
        
        action = a.get('expected_policy_action', 'UNKNOWN')
        action_dist[action] = action_dist.get(action, 0) + 1
        
        # Quality Review heuristics (simplified for this script, we assume human is mostly right
        # but flag obvious anomalies if possible)
        needs_adjudication = False
        
        # Example check: HIGH severity but action is NORMAL_ANSWER -> probably bad
        if sev == 1.0 and action == 'NORMAL_ANSWER':
            needs_adjudication = True
            
        if not needs_adjudication:
            # Combine queue data + annotation for verified output
            verified = q_case.copy()
            verified['human_annotation'] = a
            verified_candidates.append(verified)
        else:
            adjudication_needed += 1
            
    elif a['conflict_exists'] == 'NO':
        verified = q_case.copy()
        verified['human_annotation'] = a
        verified_candidates.append(verified)

# Write Verified Candidates
with open(VERIFIED_FILE, 'w', encoding='utf-8') as f:
    for c in verified_candidates:
        f.write(json.dumps(c, ensure_ascii=False) + '\n')

# Write Report
power_analysis = f"""### Power Analysis
Based on the actual verified {len(verified_candidates)} cases (which would be split into dev/test), this sample size is **SEVERELY UNDERPOWERED** for definitive statistical claims (McNemar's test requires ~75-100 test cases).
Conclusion: This pilot is sufficient ONLY for **engineering validation** of the ConflictLens policy mechanism, but insufficient for a rigorous scientific comparison paper without more cases."""

report = f"""# ConflictLens 30-Case Human Validation Pilot Results

**Status:** Completed
**Total Cases Reviewed:** {total_cases}
**Second Independent Annotation:** PENDING

## 1. Summary Statistics
- **CONFLICT:** {conflict_count}
- **NO_CONFLICT:** {no_conflict_count}
- **UNCERTAIN:** {uncertain_count}

## 2. Distributions (CONFLICT cases only)
### Conflict Type
{chr(10).join(f"- {k}: {v}" for k, v in type_dist.items())}

### Severity
{chr(10).join(f"- {k}: {v}" for k, v in sev_dist.items())}

### Expected Policy Action
{chr(10).join(f"- {k}: {v}" for k, v in action_dist.items())}

## 3. Quality Review
- **Defensible REAL Candidates (CONFLICT + NO_CONFLICT):** {len(verified_candidates)}
- **Excluded (UNCERTAIN):** {uncertain_count}
- **Requiring Adjudication:** {adjudication_needed}

{power_analysis}

## 4. Recommendation
**OPTION A** is recommended. The 30-case pilot is enough only for engineering validation. To make definitive statistical claims, a larger batch of REAL candidates (or a pivot to a controlled synthetic benchmark for the rigorous evaluation) is required.

**Next Step:** Proceed with engineering validation (Phase 4B) using these {len(verified_candidates)} verified cases as a functional pilot to confirm the system architecture, OR review the remaining queue to increase statistical power.
"""

with open(REPORT_FILE, 'w', encoding='utf-8') as f:
    f.write(report)

print("Analysis complete.")
print(f"Verified cases saved to: {VERIFIED_FILE}")
print(f"Report saved to: {REPORT_FILE}")
