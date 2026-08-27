import argparse
import json
import os

def load_jsonl(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def save_jsonl(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        for item in data:
            f.write(json.dumps(item) + "\n")

def get_input(prompt, valid_options):
    while True:
        print(f"\n{prompt}")
        print(f"Options: {', '.join(valid_options)}")
        val = input("> ").strip().upper()
        if val in valid_options:
            return val
        print("Invalid option. Please try again.")

def main():
    parser = argparse.ArgumentParser(description="ConflictLens Local Annotation Tool")
    parser.add_argument("--annotator", type=str, required=True, choices=["1", "2"], help="Annotator ID (1 or 2)")
    args = parser.parse_args()

    # Load candidates and current annotations
    queue_file = "data/benchmark/benchmark_v1/annotations/human_validation_queue.jsonl"
    anno_file = f"data/benchmark/benchmark_v1/annotations/annotator_{args.annotator}_validation.jsonl"

    if not os.path.exists(queue_file) or not os.path.exists(anno_file):
        print("Required files not found. Ensure the pilot subset has been generated.")
        return

    candidates = {c["candidate_id"]: c for c in load_jsonl(queue_file)}
    annotations = load_jsonl(anno_file)

    print(f"=== ConflictLens Annotation Tool (Annotator {args.annotator}) ===")
    
    for i, anno in enumerate(annotations):
        if anno.get("conflict_exists") != "":
            continue # Already annotated

        c_id = anno["candidate_id"]
        if c_id not in candidates:
            continue
            
        c = candidates[c_id]
        
        print("\n" + "="*80)
        print(f"Candidate {i+1} / {len(annotations)}")
        print(f"ID: {c_id}")
        print("-" * 80)
        print(f"CLAIM/QUERY: {c.get('query_or_claim')}")
        print("-" * 80)
        
        ev_list = c.get("evidence", [])
        print(f"EVIDENCE A:\n{ev_list[0] if len(ev_list) > 0 else 'N/A'}\n")
        print(f"EVIDENCE B:\n{ev_list[1] if len(ev_list) > 1 else 'N/A'}")
        print("-" * 80)
        print(f"URLS/PROVENANCE: {c.get('source_urls_or_document_ids')}")
        print("="*80)
        
        cmd = input("\nPress ENTER to begin annotating (or type 'quit' to save and exit): ").strip().lower()
        if cmd == 'quit':
            break
            
        anno["conflict_exists"] = get_input("1. Does a conflict exist between Evidence A and B?", ["YES", "NO", "UNCERTAIN"])
        anno["conflict_type"] = get_input("2. Conflict Type:", ["NO_CONFLICT", "NUMERICAL", "TEMPORAL", "VERSION", "AUTHORITY", "SEMANTIC", "NOT_APPLICABLE"])
        anno["severity"] = get_input("3. Severity:", ["LOW", "MEDIUM", "HIGH", "NOT_APPLICABLE"])
        anno["expected_policy_action"] = get_input("4. Expected Policy Action:", ["NORMAL_ANSWER", "PRESENT_CONFLICT", "ADDITIONAL_RETRIEVAL", "ABSTAIN_OR_UNCERTAIN", "NOT_APPLICABLE"])
        anno["source_A_correct"] = get_input("5. Is Source A correct?", ["YES", "NO", "UNCERTAIN", "NOT_APPLICABLE"])
        anno["source_B_correct"] = get_input("6. Is Source B correct?", ["YES", "NO", "UNCERTAIN", "NOT_APPLICABLE"])
        anno["provenance_verified"] = get_input("7. Is provenance verified (URLs exist and point to valid entities)?", ["YES", "NO", "UNCERTAIN"])
        anno["annotator_confidence"] = get_input("8. Your confidence:", ["LOW", "MEDIUM", "HIGH"])
        
        notes = input("\n9. Annotator Notes (optional, press ENTER to skip): ").strip()
        anno["annotator_notes"] = notes
        
        # Save progress after every candidate
        save_jsonl(anno_file, annotations)
        print(f"\n[+] Saved annotation for {c_id}.")
        
    print("\nAnnotation session complete or exited. Progress saved.")

if __name__ == "__main__":
    main()
