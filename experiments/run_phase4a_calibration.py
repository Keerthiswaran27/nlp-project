import os
import json
import sys
import time
from typing import List, Dict, Any

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.schemas.benchmark import BenchmarkCase
from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.report_generator import ConflictIntelligenceEngine
from conflictlens.engine.policy import AdaptiveResponsePolicy

def load_dev_cases() -> List[BenchmarkCase]:
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    dev_path = os.path.join(base_dir, "track1_dev.jsonl")
    
    cases = []
    if os.path.exists(dev_path):
        with open(dev_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip(): continue
                cases.append(BenchmarkCase.model_validate_json(line))
    return cases

def run_calibration():
    print("Starting External Phase 4A Calibration...")
    cases = load_dev_cases()
    print(f"Loaded {len(cases)} pristine Dev cases.")
    
    if len(cases) == 0:
        print("ERROR: No dev cases found.")
        return
        
    engine = ConflictIntelligenceEngine()
    
    # 1. Precompute Phase 1/2 outputs to save time
    print("Extracting frozen Phase 1/2 representations...")
    case_data = []
    for case in cases:
        initial_chunks = []
        for i, c in enumerate(case.evidence_chunks):
            initial_chunks.append(
                RetrievedChunk(
                    chunk_id=c.chunk_id, document_id="doc1", text=c.text, source=c.source, 
                    metadata=c.metadata, retrieval_score=0.95, retrieval_rank=i
                )
            )
        report = engine.process(case.query, initial_chunks)
        
        # Calculate max_sev to bypass full evaluation if needed
        max_sev = 0.0
        for g in report.conflict_groups:
            if g.severity > max_sev:
                max_sev = g.severity
                
        # Calculate max_trust for the highest severity group
        # This mirrors the logic in AdaptiveResponsePolicy
        max_trust = 0.0
        if report.conflict_groups:
            max_sev_group = max(report.conflict_groups, key=lambda g: g.severity)
            for fid in max_sev_group.fact_ids:
                trust = 0.0
                for rank in report.ranked_evidence:
                    if rank.fact_id == fid:
                        trust = rank.trust_score
                        break
                if trust > max_trust:
                    max_trust = trust
                    
        case_data.append({
            "case_id": case.case_id,
            "gt_conflict": case.conflict_exists,
            "gt_policy": case.expected_policy.value if hasattr(case.expected_policy, 'value') else str(case.expected_policy),
            "report": report,
            "max_sev": max_sev,
            "max_trust": max_trust
        })
        
    print("Commencing grid search...")
    # Grid search parameters
    sev_values = [round(x * 0.01, 2) for x in range(0, 101, 1)] # 0.00 to 1.00
    trust_values = [round(x * 0.01, 2) for x in range(0, 101, 1)] # 0.00 to 1.00
    
    best_objective = -1.0
    best_thresholds = {"tau_severity": 0.5, "tau_trust": 0.5}
    best_metrics = {}
    
    # Calibration Objective:
    # We want to optimize for Conflict Detection first, then Policy Adherence.
    # Objective = F1(Detection) + 0.1 * Accuracy(Policy)
    # Tie-breaking rule: If objectives tie, prefer lower tau_severity and lower tau_trust 
    # to maximize sensitivity (fewer false negatives on detection and fewer false positive abstentions).
    
    # Pre-calculate detection F1 for tau_severity since it's independent of tau_trust
    sev_f1_map = {}
    for t_sev in sev_values:
        tp = sum(1 for c in case_data if c["gt_conflict"] and c["max_sev"] >= t_sev)
        fp = sum(1 for c in case_data if not c["gt_conflict"] and c["max_sev"] >= t_sev)
        fn = sum(1 for c in case_data if c["gt_conflict"] and c["max_sev"] < t_sev)
        
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        sev_f1_map[t_sev] = {"f1": f1, "tp": tp, "fp": fp, "fn": fn}
        
    for t_sev in sev_values:
        det_metrics = sev_f1_map[t_sev]
        f1_det = det_metrics["f1"]
        
        # If F1 is garbage, don't bother testing tau_trust grid
        if f1_det + 0.1 < best_objective:
            continue
            
        for t_trust in trust_values:
            policy = AdaptiveResponsePolicy(tau_severity=t_sev, tau_trust=t_trust)
            
            correct_policy = 0
            for c in case_data:
                decision = policy.evaluate(c["report"], is_second_round=False)
                pred_action = decision.action if hasattr(decision, 'action') else decision
                if hasattr(pred_action, 'value'): pred_action = pred_action.value
                
                if pred_action == c["gt_policy"]:
                    correct_policy += 1
                    
            policy_acc = correct_policy / len(case_data)
            
            objective = f1_det + (0.1 * policy_acc)
            
            # Tie breaking: prefer lower thresholds for sensitivity
            is_better = objective > best_objective
            if abs(objective - best_objective) < 1e-5: # Tie
                if t_sev < best_thresholds["tau_severity"]:
                    is_better = True
                elif t_sev == best_thresholds["tau_severity"] and t_trust < best_thresholds["tau_trust"]:
                    is_better = True
                    
            if is_better:
                best_objective = objective
                best_thresholds = {"tau_severity": t_sev, "tau_trust": t_trust}
                best_metrics = {
                    "detection_f1": f1_det,
                    "detection_tp": det_metrics["tp"],
                    "detection_fp": det_metrics["fp"],
                    "detection_fn": det_metrics["fn"],
                    "policy_acc": policy_acc,
                    "correct_policy_count": correct_policy
                }
                
    print(f"\nBest Thresholds: tau_severity={best_thresholds['tau_severity']}, tau_trust={best_thresholds['tau_trust']}")
    print(f"Objective: {best_objective:.4f}")
    print(f"Metrics: {best_metrics}")
    
    # Save configuration to config/thresholds.json
    config_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "config"))
    os.makedirs(config_dir, exist_ok=True)
    config_path = os.path.join(config_dir, "thresholds.json")
    
    data = {
        "thresholds": best_thresholds,
        "metadata": {
            "calibration_dataset_version": "track1_dev_30_pristine",
            "calibration_method": "external_grid_search_f1_objective",
            "timestamp": time.time(),
            "configuration_version": "v1.1-calibrated",
            "grid_search_bounds": "0.00-1.00 step 0.01",
            "selected_metrics": best_metrics
        }
    }
    
    with open(config_path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"\nSuccessfully wrote calibrated thresholds to {config_path}")
    
if __name__ == "__main__":
    run_calibration()
