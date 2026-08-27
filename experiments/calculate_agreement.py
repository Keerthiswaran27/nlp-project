import json
import numpy as np

def calculate_cohens_kappa(annotations_a, annotations_b):
    """
    Calculates Cohen's Kappa for categorical agreement.
    Expects lists of strings/enums.
    """
    if len(annotations_a) != len(annotations_b) or len(annotations_a) == 0:
        return 0.0
        
    labels = list(set(annotations_a + annotations_b))
    label_to_idx = {l: i for i, l in enumerate(labels)}
    
    n = len(annotations_a)
    n_labels = len(labels)
    
    confusion_matrix = np.zeros((n_labels, n_labels))
    
    for a, b in zip(annotations_a, annotations_b):
        confusion_matrix[label_to_idx[a], label_to_idx[b]] += 1
        
    p_o = np.trace(confusion_matrix) / n
    
    p_e = 0
    for i in range(n_labels):
        p_row = np.sum(confusion_matrix[i, :]) / n
        p_col = np.sum(confusion_matrix[:, i]) / n
        p_e += p_row * p_col
        
    if p_e == 1.0:
        return 1.0
        
    kappa = (p_o - p_e) / (1 - p_e)
    return kappa

def calculate_ordinal_agreement(severities_a, severities_b):
    """
    Calculates ordinal agreement (Mean Absolute Difference) for severity [0.0, 1.0].
    """
    if len(severities_a) != len(severities_b) or len(severities_a) == 0:
        return 0.0
        
    diffs = [abs(a - b) for a, b in zip(severities_a, severities_b) if a is not None and b is not None]
    if not diffs:
        return 0.0
        
    return 1.0 - np.mean(diffs)

def load_jsonl(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def run_agreement_analysis(annotator1_file, annotator2_file):
    try:
        a1 = load_jsonl(annotator1_file)
        a2 = load_jsonl(annotator2_file)
    except FileNotFoundError:
        print("Annotator files not found. HUMAN ANNOTATION PENDING.")
        return

    # Check if they have annotated anything
    completed_a1 = [x for x in a1 if x.get("conflict_exists")]
    completed_a2 = [x for x in a2 if x.get("conflict_exists")]
    
    if len(completed_a1) == 0 or len(completed_a2) == 0:
        print("Status: WAITING FOR HUMAN ANNOTATION (0 completed)")
        return
        
    print(f"Loaded {len(completed_a1)} annotations from A1 and {len(completed_a2)} from A2.")
    
    # Align by candidate ID
    a1_map = {x["candidate_id"]: x for x in completed_a1}
    a2_map = {x["candidate_id"]: x for x in completed_a2}
    
    common_ids = set(a1_map.keys()).intersection(set(a2_map.keys()))
    if not common_ids:
        print("No overlapping annotated candidates found.")
        return
        
    print(f"Calculating agreement on {len(common_ids)} common candidates...")
    
    c_exists_1, c_exists_2 = [], []
    c_type_1, c_type_2 = [], []
    c_action_1, c_action_2 = [], []
    c_src_a_1, c_src_a_2 = [], []
    c_src_b_1, c_src_b_2 = [], []
    sev_1, sev_2 = [], []
    
    sev_map = {"LOW": 0.2, "MEDIUM": 0.5, "HIGH": 0.9, "NOT_APPLICABLE": 0.0}
    
    for cid in common_ids:
        r1, r2 = a1_map[cid], a2_map[cid]
        
        c_exists_1.append(r1.get("conflict_exists", "UNCERTAIN"))
        c_exists_2.append(r2.get("conflict_exists", "UNCERTAIN"))
        
        c_type_1.append(r1.get("conflict_type", "NOT_APPLICABLE"))
        c_type_2.append(r2.get("conflict_type", "NOT_APPLICABLE"))
        
        c_action_1.append(r1.get("expected_policy_action", "NOT_APPLICABLE"))
        c_action_2.append(r2.get("expected_policy_action", "NOT_APPLICABLE"))
        
        c_src_a_1.append(r1.get("source_A_correct", "NOT_APPLICABLE"))
        c_src_a_2.append(r2.get("source_A_correct", "NOT_APPLICABLE"))
        
        c_src_b_1.append(r1.get("source_B_correct", "NOT_APPLICABLE"))
        c_src_b_2.append(r2.get("source_B_correct", "NOT_APPLICABLE"))
        
        s1 = sev_map.get(r1.get("severity", "NOT_APPLICABLE"), 0.0)
        s2 = sev_map.get(r2.get("severity", "NOT_APPLICABLE"), 0.0)
        sev_1.append(s1)
        sev_2.append(s2)
        
    print(f"Cohen's Kappa (conflict_exists): {calculate_cohens_kappa(c_exists_1, c_exists_2):.3f}")
    print(f"Cohen's Kappa (conflict_type): {calculate_cohens_kappa(c_type_1, c_type_2):.3f}")
    print(f"Cohen's Kappa (expected_policy_action): {calculate_cohens_kappa(c_action_1, c_action_2):.3f}")
    print(f"Cohen's Kappa (source_A_correct): {calculate_cohens_kappa(c_src_a_1, c_src_a_2):.3f}")
    print(f"Cohen's Kappa (source_B_correct): {calculate_cohens_kappa(c_src_b_1, c_src_b_2):.3f}")
    print(f"Ordinal Agreement (severity): {calculate_ordinal_agreement(sev_1, sev_2):.3f}")

if __name__ == "__main__":
    print("ConflictLens Agreement Calculator")
    run_agreement_analysis(
        "data/benchmark/benchmark_v1/annotations/annotator_1.jsonl",
        "data/benchmark/benchmark_v1/annotations/annotator_2.jsonl"
    )
