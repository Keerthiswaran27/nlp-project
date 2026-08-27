import json

def validate():
    file_path = "data/benchmark/benchmark_v1/candidates/combined_candidates.jsonl"
    count = 0
    errors = 0
    ids = set()
    
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            count += 1
            record = json.loads(line)
            
            # Check required fields
            required = ["candidate_id", "source_dataset", "query_or_claim", "evidence", "candidate_conflict_type", "verification_status"]
            for req in required:
                if req not in record:
                    print(f"Record {count} missing required field: {req}")
                    errors += 1
                    break
            
            # Check unique IDs
            c_id = record.get("candidate_id")
            if c_id in ids:
                print(f"Record {count} has duplicate ID: {c_id}")
                errors += 1
            ids.add(c_id)
            
            # Ensure NO final human labels
            if "human_ground_truth" in record or "expected_policy_action" in record:
                print(f"Record {count} has final benchmark contamination")
                errors += 1
                
    print(f"Validation complete. Processed {count} candidates. Errors: {errors}")

if __name__ == "__main__":
    validate()
