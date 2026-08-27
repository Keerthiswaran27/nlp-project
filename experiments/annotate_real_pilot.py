"""
ConflictLens Annotation Interface — 30-Case REAL Pilot
Optimized for speed and accuracy.
"""
import json
import os
import sys

QUEUE_FILE = 'data/benchmark/benchmark_v1/annotations/real_human_pilot_30.jsonl'
OUT_FILE = 'data/benchmark/benchmark_v1/annotations/real_pilot_annotator_1.jsonl'

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_queue():
    with open(QUEUE_FILE, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def load_progress():
    if not os.path.exists(OUT_FILE):
        return []
    with open(OUT_FILE, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def save_progress(completed):
    # Atomic write to temporary file, then rename
    tmp_file = OUT_FILE + '.tmp'
    with open(tmp_file, 'w', encoding='utf-8') as f:
        for item in completed:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    os.replace(tmp_file, OUT_FILE)

def prompt_choice(prompt, valid_choices):
    valid_choices_upper = [c.upper() for c in valid_choices]
    while True:
        resp = input(prompt).strip().upper()
        if resp in valid_choices_upper:
            return resp
        elif resp == 'BACK':
            return 'BACK'
        print(f"Invalid choice. Must be one of {valid_choices} or BACK.")

def main(dry_run=False):
    if not os.path.exists(QUEUE_FILE):
        print(f"Queue file not found: {QUEUE_FILE}")
        return

    queue = load_queue()
    if dry_run:
        print("--- DRY RUN MODE: Only running 2 cases ---")
        queue = queue[:2]

    completed = load_progress() if not dry_run else []
    completed_ids = {c['candidate_id']: c for c in completed}
    
    total_cases = len(queue)
    idx = 0
    
    # Fast forward to first incomplete if not dry run
    if not dry_run:
        while idx < total_cases and queue[idx]['candidate_id'] in completed_ids:
            idx += 1

    while idx < total_cases:
        case = queue[idx]
        cid = case['candidate_id']
        
        clear_screen()
        print("-" * 70)
        print(f"CASE {idx + 1} / {total_cases}")
        print(f"Case ID: {cid}")
        print("-" * 70)
        print(f"QUERY / CLAIM:\n{case['query']}\n")
        print(f"EVIDENCE A:\n{case['evidence_A']}\n")
        print(f"EVIDENCE B:\n{case['evidence_B']}\n")
        print(f"SOURCE URLS:")
        for url in case.get('source_urls', []):
            print(f"  - {url}")
        print("-" * 70)

        # Question 1
        q1 = prompt_choice(
            "Q1. Do the two pieces of evidence make incompatible claims about the SAME underlying fact?\n[C] CONFLICT\n[N] NO CONFLICT\n[U] UNCERTAIN\n> ",
            ['C', 'N', 'U']
        )
        if q1 == 'BACK':
            if idx > 0:
                idx -= 1
            continue

        result = {
            'candidate_id': cid,
            'annotator': 'annotator_1',
            'conflict_exists': {'C': 'YES', 'N': 'NO', 'U': 'UNCERTAIN'}[q1]
        }

        if q1 == 'C':
            # Question 2
            q2 = prompt_choice(
                "\nQ2. Conflict type:\n1 = NUMERICAL\n2 = TEMPORAL\n3 = VERSION\n4 = AUTHORITY\n5 = SEMANTIC\n> ",
                ['1', '2', '3', '4', '5']
            )
            if q2 == 'BACK': continue
            type_map = {'1':'NUMERICAL', '2':'TEMPORAL', '3':'VERSION', '4':'AUTHORITY', '5':'SEMANTIC'}
            result['conflict_type'] = type_map[q2]

            # Question 3
            q3 = prompt_choice(
                "\nQ3. Severity:\n[L] LOW\n[M] MEDIUM\n[H] HIGH\n> ",
                ['L', 'M', 'H']
            )
            if q3 == 'BACK': continue
            sev_map = {'L': 0.33, 'M': 0.66, 'H': 1.0}
            result['severity'] = sev_map[q3]

            # Question 4
            q4 = prompt_choice(
                "\nQ4. Expected policy action:\n1 = NORMAL_ANSWER\n2 = ADDITIONAL_RETRIEVAL\n3 = PRESENT_CONFLICT\n4 = ABSTAIN_OR_UNCERTAIN\n> ",
                ['1', '2', '3', '4']
            )
            if q4 == 'BACK': continue
            action_map = {'1':'NORMAL_ANSWER', '2':'ADDITIONAL_RETRIEVAL', '3':'PRESENT_CONFLICT', '4':'ABSTAIN_OR_UNCERTAIN'}
            result['expected_policy_action'] = action_map[q4]

            # Question 5
            q5 = input("\nQ5. Short justification (or ENTER to skip):\n> ")
            if q5.strip().upper() == 'BACK': continue
            result['reasoning'] = q5.strip()
        else:
            # If NO_CONFLICT or UNCERTAIN
            q5 = input(f"\nShort reason for {result['conflict_exists']} (or ENTER to skip):\n> ")
            if q5.strip().upper() == 'BACK': continue
            result['reasoning'] = q5.strip()

        # Save result
        if cid in completed_ids:
            # Update existing
            for i, c in enumerate(completed):
                if c['candidate_id'] == cid:
                    completed[i] = result
                    break
        else:
            completed.append(result)
            completed_ids[cid] = result
            
        if not dry_run:
            save_progress(completed)
        idx += 1

    clear_screen()
    print(f"\n{total_cases}/{total_cases} COMPLETE")
    print(f"Results saved to {OUT_FILE}")

if __name__ == '__main__':
    dry_run = '--dry-run' in sys.argv
    main(dry_run)
