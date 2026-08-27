import json
import random

def prepare_pilot_annotation():
    input_file = "data/benchmark/benchmark_v1/candidates/human_review_queue.jsonl"
    pilot_queue_file = "data/benchmark/benchmark_v1/annotations/pilot_queue.jsonl"
    annotator_1_file = "data/benchmark/benchmark_v1/annotations/annotator_1.jsonl"
    annotator_2_file = "data/benchmark/benchmark_v1/annotations/annotator_2.jsonl"
    adjudicated_file = "data/benchmark/benchmark_v1/annotations/adjudicated.jsonl"
    
    with open(input_file, 'r', encoding='utf-8') as f:
        queue = [json.loads(line) for line in f if line.strip()]
        
    # We want a mix of REVIEW_WORTHY and AMBIGUOUS
    review_worthy = [c for c in queue if c.get("screening_status") == "REVIEW_WORTHY"]
    ambiguous = [c for c in queue if c.get("screening_status") == "AMBIGUOUS"]
    
    # 10 of each if possible
    pilot_subset = review_worthy[:10] + ambiguous[:10]
    
    # Write pilot queue
    with open(pilot_queue_file, 'w', encoding='utf-8') as f:
        for c in pilot_subset:
            f.write(json.dumps(c) + "\n")
            
    # Generate empty annotation schema for both annotators
    def create_empty_annotations(file_path):
        with open(file_path, 'w', encoding='utf-8') as f:
            for c in pilot_subset:
                anno = {
                    "candidate_id": c["candidate_id"],
                    "conflict_exists": "",
                    "conflict_type": "",
                    "severity": "",
                    "expected_policy_action": "",
                    "source_A_correct": "",
                    "source_B_correct": "",
                    "provenance_verified": "",
                    "annotator_confidence": "",
                    "annotator_notes": ""
                }
                f.write(json.dumps(anno) + "\n")
                
    create_empty_annotations(annotator_1_file)
    create_empty_annotations(annotator_2_file)
    
    # Create empty adjudicated file
    with open(adjudicated_file, 'w', encoding='utf-8') as f:
        pass
        
    print(f"Prepared 20 pilot candidates.")
    print(f"Annotator files created at {annotator_1_file} and {annotator_2_file}")

if __name__ == "__main__":
    prepare_pilot_annotation()
