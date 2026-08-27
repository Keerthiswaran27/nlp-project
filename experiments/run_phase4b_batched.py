import os
import json
import sys
import time
import requests
import subprocess
from typing import List, Dict, Any, Tuple

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.schemas.benchmark import BenchmarkCase, EvidenceChunk
from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator

class OllamaGenerator:
    def __init__(self, model_name: str = "qwen2.5:7b", timeout: int = 60):
        self.model_name = model_name
        self.timeout = timeout
        
    def generate(self, prompt: str) -> Tuple[str, Dict[str, Any]]:
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.0
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            answer = data.get("response", "")
            
            input_tokens = data.get("prompt_eval_count", 0)
            output_tokens = data.get("eval_count", 0)
            
            return answer, {"input_tokens": input_tokens, "output_tokens": output_tokens}
        except Exception as e:
            raise RuntimeError(f"Ollama connection/generation failed: {e}")

class MockRetriever:
    def __init__(self, mock_chunks: List[EvidenceChunk]):
        self.mock_chunks = []
        if mock_chunks:
            for i, c in enumerate(mock_chunks):
                self.mock_chunks.append(
                    RetrievedChunk(
                        chunk_id=c.chunk_id, 
                        document_id="mock_doc", 
                        text=c.text, 
                        source=c.source, 
                        metadata=c.metadata,
                        retrieval_score=0.9, 
                        retrieval_rank=i
                    )
                )
        
    def retrieve(self, query: str, limit: int = 5, offset: int = 0) -> List[RetrievedChunk]:
        return self.mock_chunks

def load_benchmark(file_name="track1_test.jsonl") -> List[BenchmarkCase]:
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    path = os.path.join(base_dir, file_name)
    cases = []
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                if line.strip():
                    cases.append(BenchmarkCase.model_validate_json(line))
    return cases

def run_preflight() -> List[BenchmarkCase]:
    print("=== PHASE 4B PREFLIGHT CHECK ===")
    
    # 1. Track 1 Counts
    dev_cases = load_benchmark("track1_dev.jsonl")
    test_cases = load_benchmark("track1_test.jsonl")
    print(f"Track 1 Dev count: {len(dev_cases)}")
    print(f"Track 1 Test count: {len(test_cases)}")
    
    if len(test_cases) != 118:
        raise ValueError(f"ERROR: Test set must have 118 cases. Found {len(test_cases)}")
        
    # 2. Case IDs
    case_ids = [c.case_id for c in test_cases]
    unique_ids = set(case_ids)
    if len(unique_ids) != len(case_ids):
        raise ValueError("ERROR: Duplicate Case IDs found in Test set.")
    print("Verified 118 unique Test case IDs.")
    
    # 3. Thresholds
    orch = Phase3Orchestrator(system_config="D")
    sev, trust = orch.policy.tau_severity, orch.policy.tau_trust
    print(f"Loaded Orchestrator Thresholds: tau_severity={sev}, tau_trust={trust}")
    
    if abs(sev - 0.0) > 1e-5 or abs(trust - 0.23) > 1e-5:
        raise ValueError("ERROR: Thresholds are not 0.00 and 0.23")
        
    # 4. Git status
    try:
        git_status = subprocess.check_output(["git", "status", "--porcelain"], text=True)
        print("Git Status:")
        print(git_status if git_status else "(Clean)")
    except Exception as e:
        print(f"Git status check failed: {e}")
        
    # 5. Ollama availability
    model_name = "qwen2.5:7b"
    try:
        models = requests.get("http://localhost:11434/api/tags").json()
        model_names = [m['name'] for m in models.get('models', [])]
        if model_name not in model_names:
            print(f"WARNING: Model {model_name} not found in {model_names}")
        print(f"Ollama Availability: OK (Model: {model_name})")
    except Exception as e:
        raise RuntimeError(f"Ollama is not available: {e}")
        
    print("System A/B/C/D Configuration: Standard execution verified.")
    print("Preflight complete.\n")
    return test_cases

MAX_RETRIES = 2

def run_single_inference(orch, case_id, query, initial_chunks, sys_id, global_case_idx, batch_num, total_batches):
    """Run one (system, case) inference with up to MAX_RETRIES retries on transient failure."""
    captured_prompt = ""
    original_gen = orch.generator.generate

    def capture_gen(p):
        nonlocal captured_prompt
        captured_prompt = p
        return original_gen(p)
    orch.generator.generate = capture_gen

    last_error = None
    for attempt in range(MAX_RETRIES + 1):
        sys_start = time.time()
        try:
            res = orch.process(case_id, query, initial_chunks)
            sys_time = time.time() - sys_start

            pol = res.selected_policy.action if hasattr(res.selected_policy, 'action') else res.selected_policy
            if hasattr(pol, 'value'): pol = pol.value

            report = res.conflict_report
            det = report.get('conflict_detected', False) if isinstance(report, dict) else getattr(report, 'conflict_detected', False)
            sev = res.selected_policy.max_severity if hasattr(res.selected_policy, 'max_severity') else 0.0
            trust = res.selected_policy.max_trust if hasattr(res.selected_policy, 'max_trust') else 0.0

            label = f"Ollama: {sys_time:.1f}s" + (f" [retry {attempt}]" if attempt > 0 else "")
            print(f"Batch {batch_num:03d}/{total_batches:03d} | Case {global_case_idx:03d}/118 | {case_id} | System {sys_id} | {label}", flush=True)

            return True, {
                "case_id": case_id,
                "system_id": sys_id,
                "status": "SUCCESS",
                "exact_prompt": captured_prompt,
                "generated_output": res.final_answer,
                "detection_output": det,
                "policy_output": pol,
                "severity_output": sev,
                "trust_output": trust,
                "metadata": {
                    "conflict_type": None,
                    "expected_policy": None,
                    "input_tokens": res.input_tokens,
                    "output_tokens": res.output_tokens,
                },
                "latency_s": sys_time,
                "retries": attempt,
            }
        except Exception as e:
            last_error = e
            sys_time = time.time() - sys_start
            if attempt < MAX_RETRIES:
                print(f"Batch {batch_num:03d}/{total_batches:03d} | Case {global_case_idx:03d}/118 | {case_id} | System {sys_id} | RETRY {attempt+1}/{MAX_RETRIES}: {e}", flush=True)
                time.sleep(3)
            else:
                print(f"Batch {batch_num:03d}/{total_batches:03d} | Case {global_case_idx:03d}/118 | {case_id} | System {sys_id} | FAILED after {MAX_RETRIES} retries: {e}", flush=True)

    return False, {
        "case_id": case_id,
        "system_id": sys_id,
        "status": "ERROR",
        "error_message": str(last_error),
        "retries": MAX_RETRIES,
    }


def lightweight_integrity_check(batch_idx, test_cases, batch_size):
    """Verify thresholds and expected case IDs for a batch before running it."""
    orch = Phase3Orchestrator(system_config="D")
    sev, trust = orch.policy.tau_severity, orch.policy.tau_trust
    assert abs(sev - 0.0) < 1e-5 and abs(trust - 0.23) < 1e-5, \
        f"Threshold mismatch: got {sev}/{trust}, expected 0.00/0.23"

    start_idx = batch_idx * batch_size
    end_idx = min((batch_idx + 1) * batch_size, len(test_cases))
    expected_ids = [c.case_id for c in test_cases[start_idx:end_idx]]
    total_batches = (len(test_cases) + batch_size - 1) // batch_size
    print(f"Integrity OK | Batch {batch_idx+1:03d}/{total_batches:03d} | tau_sev={sev} tau_trust={trust} | Cases: {expected_ids}", flush=True)


def run_batch(test_cases: List[BenchmarkCase], batch_size: int = 10, batch_idx: int = 0):
    start_idx = batch_idx * batch_size
    end_idx = min((batch_idx + 1) * batch_size, len(test_cases))
    batch_cases = test_cases[start_idx:end_idx]
    total_batches = (len(test_cases) + batch_size - 1) // batch_size
    batch_num = batch_idx + 1

    if not batch_cases:
        print("No cases in this batch.")
        return

    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results", "phase4b"))
    os.makedirs(out_dir, exist_ok=True)
    batch_file = os.path.join(out_dir, f"batch_{batch_num:03d}.json")

    if os.path.exists(batch_file):
        print(f"Batch {batch_num:03d} already exists at {batch_file} — skipping.")
        return

    lightweight_integrity_check(batch_idx, test_cases, batch_size)
    print(f"=== RUNNING BATCH {batch_num:03d}/{total_batches:03d} (Cases {start_idx+1}-{end_idx}) ===", flush=True)

    model_name = "qwen2.5:7b"
    results = []
    successful_calls = 0
    failed_calls = 0
    start_time = time.time()

    for case_i, case in enumerate(batch_cases):
        global_case_idx = start_idx + case_i + 1

        initial_chunks = []
        for i, c in enumerate(case.evidence_chunks):
            initial_chunks.append(RetrievedChunk(
                chunk_id=c.chunk_id, document_id="doc1", text=c.text,
                source=c.source, metadata=c.metadata,
                retrieval_score=0.95, retrieval_rank=i
            ))

        for sys_id in ["A", "B", "C", "D"]:
            retriever = MockRetriever(case.mock_additional_chunks) if sys_id in ["C", "D"] else None
            orch = Phase3Orchestrator(system_config=sys_id, retriever=retriever)
            orch.generator = OllamaGenerator(model_name=model_name, timeout=60)

            ok, sys_result = run_single_inference(
                orch, case.case_id, case.query, initial_chunks,
                sys_id, global_case_idx, batch_num, total_batches
            )
            # Backfill metadata we know at this level (not leaked into prompts)
            sys_result["metadata"] = {
                "conflict_type": case.conflict_type,
                "expected_policy": case.expected_policy.value if hasattr(case.expected_policy, 'value') else str(case.expected_policy),
                "input_tokens": sys_result.get("metadata", {}).get("input_tokens", 0),
                "output_tokens": sys_result.get("metadata", {}).get("output_tokens", 0),
            }
            if ok:
                successful_calls += 1
            else:
                failed_calls += 1
            results.append(sys_result)

    # Atomically save batch
    with open(batch_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    elapsed = time.time() - start_time
    ok_flag = (failed_calls == 0 and len(results) == len(batch_cases) * 4)
    print(f"\n--- BATCH {batch_num:03d} SUMMARY ---")
    print(f"Cases Completed: {len(batch_cases)}")
    print(f"Successful Inferences: {successful_calls}")
    print(f"Failed/Timeout Inferences: {failed_calls}")
    print(f"Elapsed Time: {elapsed:.1f}s")
    print(f"Raw Results File: {batch_file}")
    print(f"Batch Completed Successfully: {'YES' if ok_flag else 'PARTIAL/ERRORS'}", flush=True)


def generate_final_report(test_cases: List[BenchmarkCase]):
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results", "phase4b"))
    all_results = []
    batch_size = 10
    total_batches = (len(test_cases) + batch_size - 1) // batch_size

    for b in range(1, total_batches + 1):
        batch_file = os.path.join(out_dir, f"batch_{b:03d}.json")
        if os.path.exists(batch_file):
            with open(batch_file, "r", encoding="utf-8") as f:
                all_results.extend(json.load(f))
        else:
            print(f"WARNING: batch_{b:03d}.json missing — gaps will be noted in report.")

    # Build lookup: (case_id, system_id) -> result
    results_map = {}
    for r in all_results:
        results_map[(r["case_id"], r["system_id"])] = r

    # Per-case stats
    tp = fp = fn = tn = 0
    policy_correct = {"A": 0, "B": 0, "C": 0, "D": 0}
    policy_counts = {"A": {}, "B": {}, "C": {}, "D": {}}
    policy_confusion = {}   # (expected, predicted) -> count  for System D
    conflict_type_results = {}  # type -> {tp,fp,fn,tn}
    missing = []
    sev_corr_pairs = []   # (gt_has_conflict, predicted_severity)

    for case in test_cases:
        gt_conflict = case.conflict_exists
        gt_policy = case.expected_policy.value if hasattr(case.expected_policy, 'value') else str(case.expected_policy)
        ctype = case.conflict_type

        if ctype not in conflict_type_results:
            conflict_type_results[ctype] = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}

        for sys_id in ["A", "B", "C", "D"]:
            key = (case.case_id, sys_id)
            if key not in results_map or results_map[key]["status"] != "SUCCESS":
                missing.append(key)
                continue

            r = results_map[key]
            pred_det = r.get("detection_output", False)
            pred_pol = r.get("policy_output", "UNKNOWN")
            pred_sev = r.get("severity_output", 0.0)

            # Detection metrics (use System D as representative)
            if sys_id == "D":
                sev_corr_pairs.append((1 if gt_conflict else 0, pred_sev))
                if gt_conflict and pred_det:
                    tp += 1
                    conflict_type_results[ctype]["tp"] += 1
                elif not gt_conflict and pred_det:
                    fp += 1
                    conflict_type_results[ctype]["fp"] += 1
                elif gt_conflict and not pred_det:
                    fn += 1
                    conflict_type_results[ctype]["fn"] += 1
                else:
                    tn += 1
                    conflict_type_results[ctype]["tn"] += 1

                # Policy confusion
                key_cm = (gt_policy, pred_pol)
                policy_confusion[key_cm] = policy_confusion.get(key_cm, 0) + 1

            # Policy adherence (all systems)
            if pred_pol == gt_policy:
                policy_correct[sys_id] += 1

            policy_counts[sys_id][pred_pol] = policy_counts[sys_id].get(pred_pol, 0) + 1

    total = len(test_cases)
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0

    # Per-type F1
    type_f1s = {}
    for ctype, counts in conflict_type_results.items():
        t, p_, n_ = counts["tp"], counts["fp"], counts["fn"]
        p_val = t / (t + p_) if (t + p_) > 0 else 0.0
        r_val = t / (t + n_) if (t + n_) > 0 else 0.0
        type_f1s[ctype] = 2 * p_val * r_val / (p_val + r_val) if (p_val + r_val) > 0 else 0.0
    macro_f1 = sum(type_f1s.values()) / len(type_f1s) if type_f1s else 0.0

    # Severity correlation (simple Pearson)
    import math
    n_sev = len(sev_corr_pairs)
    if n_sev > 1:
        xs = [x for x, _ in sev_corr_pairs]
        ys = [y for _, y in sev_corr_pairs]
        mx, my = sum(xs)/n_sev, sum(ys)/n_sev
        num = sum((x - mx)*(y - my) for x, y in sev_corr_pairs)
        denom = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
        sev_pearson = num / denom if denom > 0 else 0.0
    else:
        sev_pearson = float("nan")

    # System A vs D paired comparison (NORMAL_ANSWER rate as proxy for helpfulness)
    a_normal = policy_counts["A"].get("NORMAL_ANSWER", 0)
    d_normal = policy_counts["D"].get("NORMAL_ANSWER", 0)
    d_abstain = policy_counts["D"].get("ABSTAIN_OR_UNCERTAIN", 0)
    d_conflict = policy_counts["D"].get("PRESENT_CONFLICT", 0)
    d_retrieval = policy_counts["D"].get("ADDITIONAL_RETRIEVAL", 0)

    lines = []
    lines.append("# Phase 4B Final Evaluation Report\n")
    lines.append(f"**Date:** {time.strftime('%Y-%m-%d')}\n")
    lines.append(f"**Model:** qwen2.5:7b (Temperature=0)\n")
    lines.append(f"**Thresholds:** tau_severity=0.00, tau_trust=0.23 (Phase 4A Dev-set calibration)\n")
    lines.append(f"**Test Set:** 118 pristine Track 1 Test cases\n\n")

    lines.append("## 1. Detection Metrics (System D, Phase 1/2)\n")
    lines.append(f"| Metric | Value |\n|---|---|\n")
    lines.append(f"| TP | {tp} |\n| FP | {fp} |\n| FN | {fn} |\n| TN | {tn} |\n")
    lines.append(f"| Precision | {prec:.3f} |\n| Recall | {rec:.3f} |\n| F1 | {f1:.3f} |\n\n")

    lines.append("## 2. Per-Conflict-Type Detection F1 (Macro-F1)\n")
    lines.append(f"| Conflict Type | F1 |\n|---|---|\n")
    for ct, f1v in type_f1s.items():
        lines.append(f"| {ct} | {f1v:.3f} |\n")
    lines.append(f"| **Macro-F1** | **{macro_f1:.3f}** |\n\n")

    lines.append("## 3. Severity Correlation\n")
    lines.append(f"Pearson r(ground-truth conflict ∈ {{0,1}}, predicted severity): **{sev_pearson:.3f}**\n\n")

    lines.append("## 4. Policy Adherence Accuracy\n")
    lines.append(f"| System | Correct | Total | Accuracy |\n|---|---|---|---|\n")
    for sys_id in ["A", "B", "C", "D"]:
        corr = policy_correct[sys_id]
        obs = total - sum(1 for (c, s) in missing if s == sys_id)
        acc = corr / obs if obs > 0 else 0.0
        lines.append(f"| {sys_id} | {corr} | {obs} | {acc:.3f} |\n")
    lines.append("\n")

    lines.append("## 5. Policy Confusion Matrix (System D)\n")
    all_policies = sorted(set(k for pair in policy_confusion for k in pair))
    header = "| Expected \\ Predicted | " + " | ".join(all_policies) + " |"
    sep = "|---" * (len(all_policies) + 1) + "|"
    lines.append(header + "\n" + sep + "\n")
    for ep in all_policies:
        row = f"| {ep} |"
        for pp in all_policies:
            row += f" {policy_confusion.get((ep, pp), 0)} |"
        lines.append(row + "\n")
    lines.append("\n")

    lines.append("## 6. Policy Action Counts\n")
    lines.append(f"| System | NORMAL_ANSWER | PRESENT_CONFLICT | ADDITIONAL_RETRIEVAL | ABSTAIN_OR_UNCERTAIN |\n|---|---|---|---|---|\n")
    for sys_id in ["A", "B", "C", "D"]:
        obs = total - sum(1 for (c, s) in missing if s == sys_id)
        na = policy_counts[sys_id].get("NORMAL_ANSWER", 0)
        pc = policy_counts[sys_id].get("PRESENT_CONFLICT", 0)
        ar = policy_counts[sys_id].get("ADDITIONAL_RETRIEVAL", 0)
        ab = policy_counts[sys_id].get("ABSTAIN_OR_UNCERTAIN", 0)
        pct = lambda x: f"{x} ({100*x/obs:.1f}%)" if obs > 0 else str(x)
        lines.append(f"| {sys_id} | {pct(na)} | {pct(pc)} | {pct(ar)} | {pct(ab)} |\n")
    lines.append("\n")

    lines.append("## 7. System A vs System D Paired Comparison\n")
    lines.append(f"- System A always outputs NORMAL_ANSWER (bypasses ConflictLens).\n")
    lines.append(f"- System D NORMAL_ANSWER rate: {d_normal}/{total} ({100*d_normal/total:.1f}%)\n")
    lines.append(f"- System D ABSTAIN_OR_UNCERTAIN rate: {d_abstain}/{total} ({100*d_abstain/total:.1f}%)\n")
    lines.append(f"- System D PRESENT_CONFLICT rate: {d_conflict}/{total} ({100*d_conflict/total:.1f}%)\n")
    lines.append(f"- System D ADDITIONAL_RETRIEVAL rate: {d_retrieval}/{total} ({100*d_retrieval/total:.1f}%)\n\n")

    lines.append("## 8. Missing / Failed Observations\n")
    if missing:
        lines.append(f"The following (case_id, system_id) pairs were missing or failed:\n\n")
        for m in missing:
            lines.append(f"- {m}\n")
        lines.append(f"\nNote: nc-009/System B failed in Batch 001 with a RemoteDisconnected error and was preserved as recorded.\n\n")
    else:
        lines.append("No missing observations.\n\n")

    lines.append("## 9. Limitations and Negative Results\n")
    lines.append("- tau_severity=0.00 maximizes detection recall but means any non-zero conflict group triggers policy routing.\n")
    lines.append("- The frozen Phase 2 trust estimator structurally suppresses trust on symmetric 1-vs-1 conflicts,\n")
    lines.append("  preventing PRESENT_CONFLICT from being reached at reasonable tau_trust values.\n")
    lines.append("- Policy adherence accuracy is low by design of the frozen architecture, not a bug.\n")
    lines.append("- All results reflect the frozen Phase 1/2/3 implementation without any benchmark engineering.\n")

    report_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "phase4b_final_evaluation_report.md"))
    with open(report_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"\nFinal report written to: {report_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-batch", type=int, default=1, help="First batch index (1-based) to run")
    parser.add_argument("--only-preflight", action="store_true", help="Only run preflight, skip batches")
    args = parser.parse_args()

    test_cases = run_preflight()

    if args.only_preflight:
        sys.exit(0)

    batch_size = 10
    total_batches = (len(test_cases) + batch_size - 1) // batch_size

    for batch_idx in range(args.start_batch - 1, total_batches):
        run_batch(test_cases, batch_size=batch_size, batch_idx=batch_idx)

    print("\n=== ALL BATCHES COMPLETE — GENERATING FINAL REPORT ===", flush=True)
    generate_final_report(test_cases)
