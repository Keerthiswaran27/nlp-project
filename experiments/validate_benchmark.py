import json
import os
import jsonschema
from collections import Counter

def load_schema(schema_path):
    with open(schema_path, 'r') as f:
        return json.load(f)

def validate_benchmark(data_path, schema_path):
    schema = load_schema(schema_path)
    
    cases = []
    with open(data_path, 'r') as f:
        for i, line in enumerate(f):
            if not line.strip(): continue
            try:
                case = json.loads(line)
                jsonschema.validate(instance=case, schema=schema)
                cases.append(case)
            except Exception as e:
                print(f"Schema Error in {data_path} at line {i+1}: {str(e)}")
                return False

    case_ids = [c["case_id"] for c in cases]
    if len(case_ids) != len(set(case_ids)):
        duplicates = [item for item, count in Counter(case_ids).items() if count > 1]
        print(f"Duplicate case_ids found: {duplicates}")
        return False

    queries = [c["query"] for c in cases]
    if len(queries) != len(set(queries)):
        duplicates = [item for item, count in Counter(queries).items() if count > 1]
        print(f"Duplicate queries found: {duplicates}")
        return False

    # Check REAL vs CONTROLLED consistency
    for c in cases:
        if c["case_type"] not in ["REAL", "CONTROLLED"]:
            print(f"Invalid case_type in {c['case_id']}: {c['case_type']}")
            return False
            
    print(f"Validation successful for {len(cases)} cases in {data_path}.")
    return True

if __name__ == "__main__":
    schema_file = "data/benchmark/pilot/annotation_schema.json"
    pilot_file = "data/benchmark/pilot/pilot.jsonl"
    
    if os.path.exists(pilot_file) and os.path.exists(schema_file):
        validate_benchmark(pilot_file, schema_file)
    else:
        print("Required files not found. Are you running from the project root?")
